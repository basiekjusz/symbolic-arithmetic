"""Residual-stream activations of Qwen3.5-9B on the probing transcripts (CUDA GPU).

    pip install torch "transformers>=5.7" flash-linear-attention numpy   # in a GPU environment
    python scripts/extract_activations.py --out runs/probing/activations

Each transcript (prompt and the API model's response) is run through the open-weight model with teacher
forcing, and the residual stream after the embedding and after every block is saved at four kinds of
positions:

    A  every operand-digit token of the displayed expression in the prompt
    B  the last prompt token
    C  the token before each digit of the decoded expression ("X + Y" in ordinary digits) in the response
    D  the token before the ordinary digit of each explicit decoding step ("Displayed 7 -> Ordinary 1")

Writes acts_<kind>.npy (float16, positions x layers x hidden), meta_<kind>.jsonl, items.jsonl and
extract_stats.json. ``local_agrees`` records whether the local model's greedy next token equals the
transcript at a C or D position.
"""

from __future__ import annotations

import argparse
import json
import re
import time
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForImageTextToText, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
MODEL = "Qwen/Qwen3.5-9B"
REVISION = "c202236235762e1c871ad0ccb60c8ee5ba337b9a"
OPERANDS_RE = re.compile(r"(?<!\d)(\d+)\s*\+\s*(\d+)(?!\d)")
DECODE_STEP_RE = re.compile(r"[Dd]isplayed[^\n\d]{0,20}?(\d)(?!\d)[^\n\d]{0,60}?[Oo]rdinary[^\n\d]{0,20}?(\d)(?!\d)")


def load_rows() -> list[dict]:
    """Transcripts in the order of extraction: remapped problems first, then regular."""
    items = {r["id"]: r for r in map(json.loads, (ROOT / "data" / "probing.jsonl").open())}
    rows = []
    for line in (ROOT / "runs" / "probing" / "qwen3.5-9b-deepinfra.jsonl").open():
        response = json.loads(line)
        rows.append({"doc": items[response["id"]], "response": response["response"]})
    from symarith.extraction import answer

    for row in rows:
        row["correct"] = answer(row["response"]) == row["doc"]["answer"]
    return sorted(rows, key=lambda r: (r["doc"]["condition"] != "digit", r["doc"]["problem_id"]))


def encode(tokenizer, text: str) -> tuple[list[int], list[tuple[int, int]]]:
    enc = tokenizer(text, add_special_tokens=False, return_offsets_mapping=True)
    return enc["input_ids"], enc["offset_mapping"]


def token_at(offsets: list[tuple[int, int]], char: int) -> int:
    return next(i for i, (start, end) in enumerate(offsets) if start <= char < end)


def operand_digits(doc: dict) -> list[dict]:
    """One record per operand digit, left to right, with its displayed symbol and true value."""
    out = []
    for operand, (true, shown) in enumerate(zip((str(doc["num1"]), str(doc["num2"])), doc["expression"].split(" + "))):
        for k, (value, symbol) in enumerate(zip(true, shown)):
            out.append({"operand": operand, "index": k, "place": len(true) - 1 - k, "value": int(value),
                        "symbol": int(symbol)})
    return out


def find_decoded(doc: dict, response: str) -> re.Match | None:
    """The first "X + Y" in the response with the operands' lengths that is not the displayed expression."""
    a, b = str(doc["num1"]), str(doc["num2"])
    shown = tuple(doc["expression"].split(" + "))
    for m in OPERANDS_RE.finditer(response):
        if len(m.group(1)) != len(a) or len(m.group(2)) != len(b):
            continue
        if (m.group(1), m.group(2)) == shown and shown != (a, b):
            continue
        return m
    return None


class ResidualCapture:
    """Forward hooks keeping the residual stream at selected positions after the embedding and each block."""

    def __init__(self, model):
        backbones = [m for m in model.modules()
                     if hasattr(m, "embed_tokens") and isinstance(getattr(m, "layers", None), torch.nn.ModuleList)]
        assert len(backbones) == 1
        self.n_layers = len(backbones[0].layers)
        self.positions, self.states = None, []
        for module in (backbones[0].embed_tokens, *backbones[0].layers):
            module.register_forward_hook(self._hook)

    def _hook(self, module, inputs, output):
        h = output[0] if isinstance(output, tuple) else output
        self.states.append(h[0, self.positions].float().cpu())


@torch.inference_mode()
def forward(model, capture: ResidualCapture, ids: list[int], positions: list[int]):
    device = model.get_input_embeddings().weight.device
    capture.positions, capture.states = torch.tensor(positions, device=device), []
    preds = model(input_ids=torch.tensor([ids], device=device), use_cache=False).logits[0].argmax(-1).cpu().numpy()
    return torch.stack(capture.states, dim=1).numpy(), preds


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=ROOT / "runs" / "probing" / "activations")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    model = AutoModelForImageTextToText.from_pretrained(MODEL, revision=REVISION, dtype=torch.bfloat16, device_map="cuda")
    model.eval()
    capture = ResidualCapture(model)
    rows = load_rows()[: args.limit]

    args.out.mkdir(parents=True, exist_ok=True)
    meta, acts = {k: [] for k in "ABCD"}, {k: [] for k in "ABCD"}
    items, t_start = [], time.time()
    for n, row in enumerate(rows):
        doc, response = row["doc"], row["response"]
        prompt = tokenizer.apply_chat_template([{"role": "user", "content": doc["prompt"]}], add_generation_prompt=True,
                                               enable_thinking=False, tokenize=False)
        p_ids, p_off = encode(tokenizer, prompt)
        r_ids, r_off = encode(tokenizer, response)
        ids = p_ids + r_ids
        digits = operand_digits(doc)

        expr_start = prompt.rindex("Expression: ") + len("Expression: ")
        a_pos = [token_at(p_off, expr_start + i) for i, ch in enumerate(doc["expression"]) if ch.isdigit()]
        assert [tokenizer.decode([p_ids[t]]) for t in a_pos] == [str(d["symbol"]) for d in digits]
        b_pos = len(p_ids) - 1
        m = find_decoded(doc, response)
        c_records, d_records = [], []
        if m is not None:
            chars = [m.start(1) + i for i in range(len(m.group(1)))] + [m.start(2) + i for i in range(len(m.group(2)))]
            for d, ch, w in zip(digits, chars, m.group(1) + m.group(2)):
                t = len(p_ids) + token_at(r_off, ch)
                assert tokenizer.decode([ids[t]]) == w
                c_records.append({**d, "pos": t - 1, "written": int(w), "digit_token": t})
            inverse = {int(v): int(k) for k, v in doc["digit_mapping"].items()}
            symbols = {d["symbol"] for d in digits}
            for step in DECODE_STEP_RE.finditer(response[: m.start()]):
                symbol, w = int(step.group(1)), step.group(2)
                if symbol in symbols:
                    t = len(p_ids) + token_at(r_off, step.start(2))
                    assert tokenizer.decode([ids[t]]) == w
                    d_records.append({"symbol": symbol, "value": inverse[symbol], "written": int(w), "pos": t - 1,
                                      "digit_token": t})
        positions = a_pos + [b_pos] + [r["pos"] for r in c_records] + [r["pos"] for r in d_records]
        end = max(positions) + 1 if not c_records else max(r["digit_token"] for r in c_records) + 1
        t0 = time.time()
        states, preds = forward(model, capture, ids[:end], positions)
        seconds = time.time() - t0
        states = states.astype(np.float16)

        agree = [int(preds[i] == ids[i + 1]) for i in range(len(p_ids) - 1, end - 1)]
        base = {"problem_id": doc["problem_id"], "condition": doc["condition"], "digit_count": doc["digit_count"],
                "item_correct": row["correct"]}
        for d, t, s in zip(digits, a_pos, states[: len(a_pos)]):
            meta["A"].append({**base, **d, "pos": t})
            acts["A"].append(s)
        meta["B"].append({**base, "digits": digits, "pos": b_pos})
        acts["B"].append(states[len(a_pos)])
        rest = states[len(a_pos) + 1:]
        for kind, records, part in (("C", c_records, rest[: len(c_records)]), ("D", d_records, rest[len(c_records):])):
            for r, s in zip(records, part):
                meta[kind].append({**base, **r, "local_agrees": int(preds[r["pos"]] == ids[r["digit_token"]])})
                acts[kind].append(s)
        items.append({**base, "prompt_tokens": len(p_ids), "response_tokens": len(r_ids), "forward_tokens": end,
                      "seconds": seconds, "agree": sum(agree), "agree_n": len(agree), "decoded_found": m is not None})
        if n % 25 == 0:
            print(f"[{n + 1}/{len(rows)}] {doc['condition']} {doc['problem_id']} {end} tokens, {seconds:.2f}s", flush=True)

    for kind in acts:
        if acts[kind]:
            np.save(args.out / f"acts_{kind}.npy", np.stack(acts[kind]))
            (args.out / f"meta_{kind}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in meta[kind]))
    (args.out / "items.jsonl").write_text("".join(json.dumps(r) + "\n" for r in items))
    stats = {"model": MODEL, "revision": REVISION, "backend": "torch", "dtype": "bfloat16",
             "torch": torch.__version__, "gpu": torch.cuda.get_device_name(), "n_layers": capture.n_layers,
             "n_items": len(items), "wall_seconds": time.time() - t_start,
             "n_positions": {k: len(v) for k, v in acts.items()},
             "token_agreement": sum(i["agree"] for i in items) / max(1, sum(i["agree_n"] for i in items)),
             "digit_agreement": {k: float(np.mean([r["local_agrees"] for r in meta[k]])) for k in "CD" if meta[k]}}
    (args.out / "extract_stats.json").write_text(json.dumps(stats, indent=2))
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
