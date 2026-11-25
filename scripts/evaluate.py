"""Query models on a problem set through lm-eval and collect their responses.

    uv run python scripts/evaluate.py main                      # every model of the experiment
    uv run python scripts/evaluate.py main --models gpt-4o --limit 5

Models, providers and request settings are in configs/models.json; the API key is read from the
variable named there (OPENROUTER_API_KEY). Responses are cached in .cache/, so an interrupted run
resumes without repeating requests. Each model's responses end up in runs/<experiment>/<model>.jsonl
in the format of the published runs dataset.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from symarith.lmeval import TASKS
from symarith.lmeval.models import text_hash

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "configs" / "models.json").read_text())


def run(experiment: str, name: str, only: str | None, limit: int | None) -> Path:
    model, generation = CONFIG["models"][name], CONFIG["generation"]
    out = ROOT / "runs" / experiment / name
    out.mkdir(parents=True, exist_ok=True)
    model_args = ",".join([
        f"model={model['model']}", f"base_url={CONFIG['api']['base_url']}",
        f"num_concurrent={model.get('concurrency', generation['concurrency'])}",
        f"timeout={generation['timeout']}", "max_retries=100", "tokenized_requests=False",
    ])
    command = [
        sys.executable, "-m", "symarith.lmeval", "--include_path", str(TASKS), "--tasks", experiment,
        "--model", "chat-completions", "--model_args", model_args, "--apply_chat_template",
        "--gen_kwargs", f"temperature={generation['temperature']},do_sample=false,max_tokens={generation['max_tokens']}",
        "--output_path", str(out / "lm-eval"), "--log_samples", "--use_cache", str(ROOT / ".cache" / experiment / name),
    ]
    rows = [json.loads(line) for line in (ROOT / "data" / f"{experiment}.jsonl").open()]
    indices = [i for i, row in enumerate(rows) if not only or row[only]][:limit]
    if only or limit is not None:
        command += ["--samples", json.dumps({experiment: indices})]
    env = {**os.environ, "OPENAI_API_KEY": os.environ[CONFIG["api"]["token_env"]],
           "SYMARITH_REQUEST_FIELDS": json.dumps(model["request"]),
           "SYMARITH_RESPONSE_LOG": str(out / "responses.log.jsonl")}
    subprocess.run(command, check=True, cwd=ROOT, env=env)
    return collect(experiment, name)


def collect(experiment: str, name: str) -> Path:
    """Write runs/<experiment>/<name>.jsonl from the latest lm-eval samples of the model."""
    out = ROOT / "runs" / experiment / name
    samples = max((out / "lm-eval").rglob(f"samples_{experiment}_*.jsonl"), key=lambda p: p.stat().st_mtime)
    log = out / "responses.log.jsonl"
    finish = {}
    for line in log.open() if log.exists() else []:
        entry = json.loads(line)
        finish[entry["sha256"]] = entry["finish_reason"]
    path = out.with_suffix(".jsonl")
    with path.open("w") as f:
        for line in samples.open():
            sample = json.loads(line)
            response = sample["resps"][0][0]
            f.write(json.dumps({"id": sample["doc"]["id"], "model": name, "response": response,
                                "finish_reason": finish.get(text_hash(response))}, ensure_ascii=False) + "\n")
    print(f"{path}: {sum(1 for _ in path.open())} responses")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("experiment", choices=sorted(CONFIG["experiments"]))
    parser.add_argument("--models", help="comma-separated subset of the experiment's models")
    parser.add_argument("--limit", type=int, help="only the first N rows of the problem set (a smoke test)")
    args = parser.parse_args()
    entries = [e if isinstance(e, dict) else {"model": e} for e in CONFIG["experiments"][args.experiment]]
    chosen = set(args.models.split(",")) if args.models else None
    for entry in entries:
        if chosen is None or entry["model"] in chosen:
            run(args.experiment, entry["model"], entry.get("only"), args.limit)


if __name__ == "__main__":
    main()
