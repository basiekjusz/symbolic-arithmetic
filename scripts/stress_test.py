"""Query models on the stress-test problems through an OpenAI-compatible chat API.

    uv run python scripts/stress_test.py gpt-4o                     # all 500 prompts
    uv run python scripts/stress_test.py gpt-4o --lengths 4 --limit 2

Models and request fields are in configs/models.json ("stress"). Responses are appended to
runs/stress/<model>.jsonl, and prompts already answered there are skipped, so an interrupted run resumes.
Requests are sent once; a response with an upstream error, an HTTP 429 or a 5xx status is retried.

The reported GPT-6.1 run ("gpt-6.1-sol") used an Azure OpenAI deployment of the model, with no request
fields beyond max_tokens: pass its endpoint with --base-url, the deployment name with --model-id and the
key variable with --key-env to repeat it.
"""

from __future__ import annotations

import argparse
import json
import os
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "configs" / "models.json").read_text())


def call(url: str, key: str, body: dict) -> dict:
    request = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    for attempt in range(8):
        try:
            with urllib.request.urlopen(request, timeout=1800) as response:
                out = json.load(response)
            if out.get("choices"):
                return out
        except urllib.error.HTTPError as e:
            if e.code != 429 and e.code < 500:
                raise
        time.sleep(min(60, 2 ** attempt))
    raise RuntimeError("no response after 8 attempts")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("model", help="a model of configs/models.json 'stress', or any name with --model-id")
    parser.add_argument("--lengths", type=int, nargs="+", help="operand lengths (default: the model's)")
    parser.add_argument("--limit", type=int, help="first N problems per length")
    parser.add_argument("--base-url", default=CONFIG["api"]["base_url"])
    parser.add_argument("--key-env", default=CONFIG["api"]["token_env"])
    parser.add_argument("--model-id", help="model name sent to the API (default: from the config)")
    parser.add_argument("--concurrency", type=int, default=8)
    parser.add_argument("--out", type=Path, help="output file (default: runs/stress/<model>.jsonl)")
    args = parser.parse_args()
    entry = CONFIG["stress"]["models"].get(args.model, {"request": {}})
    lengths = args.lengths or entry.get("lengths") or [4, 20, 60, 120, 240]
    problems = [json.loads(line) for line in (ROOT / "data" / "stress.jsonl").open()]
    problems = [p for p in problems if p["digits"] in lengths and (args.limit is None or p["index"] < args.limit)]
    out = args.out or ROOT / "runs" / "stress" / f"{args.model}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    done = {json.loads(line)["id"] for line in out.open()} if out.exists() else set()
    todo = [p for p in problems if p["id"] not in done]
    print(f"{args.model}: {len(todo)} of {len(problems)} prompts to send")
    key = os.environ[args.key_env]

    def one(problem: dict) -> dict:
        body = {"model": args.model_id or entry["model"], "max_tokens": CONFIG["stress"]["max_tokens"],
                "messages": [{"role": "user", "content": problem["prompt"]}], **entry["request"]}
        response = call(args.base_url, key, body)
        choice, usage = response["choices"][0], response.get("usage") or {}
        return {"id": problem["id"], "model": args.model, "repeat": 0,
                "response": (choice.get("message") or {}).get("content") or "",
                "finish_reason": choice.get("finish_reason"),
                "usage": {"prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": usage.get("completion_tokens"),
                          "reasoning_tokens": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens")},
                "served_model": response.get("model"), "provider": response.get("provider")}

    with ThreadPoolExecutor(args.concurrency) as pool, out.open("a") as f:
        for n, row in enumerate(pool.map(one, todo), 1):
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()
            print(f"[{n}/{len(todo)}] {row['id']} {row['finish_reason']}")


if __name__ == "__main__":
    main()
