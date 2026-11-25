"""Stress test (Chapter 8 and Appendix): long addition under a digit remapping, five OpenAI models.

    uv run python -m symarith.analysis.stress

Each problem has a regular twin with an identity table. A pair counts only if both responses are
complete (finish reason ``stop``, nonempty). The remapping gap at each length is the paired difference,
tested with the exact McNemar test, Holm-adjusted over the tested lengths of one model; a length where
both arms are at or below 10% is not tested (floor). GPT-6.1 was queried through Azure OpenAI, with
three more calls for the first five 120-digit prompts; ``gpt-6.1-sol-openrouter`` repeats its 120- and
240-digit prompts through OpenRouter. Writes results/stress/report.md, results/stress/summary.json and
the figures stress-cross-model and stress-cross-model-by-model.
"""

from __future__ import annotations

import datetime
import json
import re
import statistics
from collections import Counter, defaultdict

from symarith.analysis.common import RESULTS, RUNS, exact_mcnemar_p, holm, items, pyplot, save, wilson, write
from symarith.extraction import answer as extract

OUT = RESULTS / "stress"
ARMS = ("regular", "remapped")
FLOOR = 0.10
REFERENCE = "gpt-6.1-sol"  # the GPT-6.1 run through Azure
SAME_ROUTE = "gpt-6.1-sol-openrouter"
MODELS = [  # release order
    {"label": "gpt-4o", "name": "GPT-4o", "released": "2024-05-13", "color": "#2a78d6", "marker": "o"},
    {"label": "gpt-4.1", "name": "GPT-4.1", "released": "2025-04-14", "color": "#c2408f", "marker": "P"},
    {"label": "gpt-5.6-sol", "name": "GPT-5.6", "released": "2026-07-09", "color": "#eb6834", "marker": "s"},
    {"label": "gpt-6.1-sol", "name": "GPT-6.1", "released": "2026-09-29", "color": "#1baf7a", "marker": "^"},
    {"label": "gpt-6.2-sol", "name": "GPT-6.2", "released": "2026-11-17", "color": "#eda100", "marker": "D"},
]
NAMES = {m["label"]: m["name"] for m in MODELS} | {SAME_ROUTE: "GPT-6.1 through OpenRouter"}


def load(model: str) -> list[dict]:
    problems = items("stress")
    return [{**problems[r["id"]], **r} for r in map(json.loads, (RUNS / "stress" / f"{model}.jsonl").open())]


def score(row: dict) -> dict:
    content = row["response"]
    answer = extract(content)
    boxes = re.findall(r"\\boxed\{(-?[A-Z0-9]+)\}", content)
    return {"answer": answer, "correct": answer == row["answer"], "empty": not content.strip(),
            "censored": row["finish_reason"] != "stop" or not content.strip(),
            "box_disagreement": bool(boxes and boxes[-1] != answer), "content": content}


def distribution(values) -> dict:
    values = sorted(v for v in values if v is not None)
    if not values:
        return {"n": 0, "mean": None, "p95": None, "max": None}
    x = (len(values) - 1) * 0.95
    lo, hi = int(x), min(int(x) + 1, len(values) - 1)
    return {"n": len(values), "mean": statistics.mean(values), "p95": values[lo] + (values[hi] - values[lo]) * (x - lo),
            "max": values[-1]}


def summarize(rows: list[dict]) -> dict:
    """Both arms of one length: accuracy over complete pairs, censored responses, tokens."""
    pairs = defaultdict(dict)
    for row in rows:
        assert row["condition"] not in pairs[row["pair_id"]], row["id"]
        pairs[row["pair_id"]][row["condition"]] = score(row)
    usable = [p for p in pairs.values() if set(p) == set(ARMS) and not any(a["censored"] for a in p.values())]
    arms = {}
    for arm in ARMS:
        arm_rows = [r for r in rows if r["condition"] == arm]
        scored = [score(r) for r in arm_rows]
        k = sum(p[arm]["correct"] for p in usable)
        arms[arm] = {
            "correct": k, "n": len(usable), "accuracy": k / len(usable) if usable else None,
            "wilson95": list(wilson(k, len(usable))) if usable else None, "responses": len(scored),
            "censored": sum(s["censored"] for s in scored), "empty": sum(s["empty"] for s in scored),
            "cutoff": sum(r["finish_reason"] == "length" for r in arm_rows),
            "reasoning_tokens": distribution(r["usage"]["reasoning_tokens"] for r in arm_rows),
            "completion_tokens": distribution(r["usage"]["completion_tokens"] for r in arm_rows),
            "box_disagreements": sum(s["box_disagreement"] for s in scored),
        }
    regular_only = sum(p["regular"]["correct"] and not p["remapped"]["correct"] for p in usable)
    remapped_only = sum(p["remapped"]["correct"] and not p["regular"]["correct"] for p in usable)
    return {"arms": arms, "pairs_usable": len(usable),
            "pairs_censored": sum(any(a["censored"] for a in p.values()) for p in pairs.values()),
            "regular_only": regular_only, "remapped_only": remapped_only,
            "exact_mcnemar_p": exact_mcnemar_p(regular_only, remapped_only) if usable else None}


def per_length(rows: list[dict]) -> dict[int, list[dict]]:
    by = defaultdict(list)
    for r in rows:
        by[r["digits"]].append(r)
    return dict(sorted(by.items()))


def decode_errors(rows: list[dict]) -> dict:
    """Wrong complete remapped answers: length, number of wrong positions, kind of each wrong digit."""
    out = {"wrong": 0, "no_answer": 0, "length_match": 0, "length_mismatch": 0, "length_delta": Counter(),
           "wrong_positions": Counter(), "digits": Counter({"carry_like": 0, "backwards": 0, "both": 0, "other": 0})}
    for r in rows:
        s = score(r)
        if r["condition"] != "remapped" or s["censored"] or s["correct"]:
            continue
        out["wrong"] += 1
        answer, gold = s["answer"], r["answer"]
        if not re.fullmatch(r"[0-9]+", answer):
            out["no_answer"] += 1
            continue
        if len(answer) != len(gold):
            out["length_mismatch"] += 1
            out["length_delta"][len(answer) - len(gold)] += 1
            continue
        out["length_match"] += 1
        inverse = {v: k for k, v in r["output_map"].items()}
        wrong = [i for i, (a, g) in enumerate(zip(answer, gold)) if a != g]
        out["wrong_positions"][min(len(wrong), 4)] += 1
        for i in wrong:
            true_digit = r["result"][i]
            carry = (int(inverse[answer[i]]) - int(true_digit)) % 10 in (1, 9)
            backwards = answer[i] == inverse[true_digit]
            out["digits"]["both" if carry and backwards else "carry_like" if carry
                          else "backwards" if backwards else "other"] += 1
    out["length_delta"] = {str(k): v for k, v in sorted(out["length_delta"].items())}
    out["wrong_positions"] = {("4+" if k == 4 else str(k)): v for k, v in sorted(out["wrong_positions"].items())}
    out["digits"] = dict(out["digits"])
    return out


READINGS = ("correct/correct", "backwards/correct", "correct/backwards", "backwards/backwards")
WORKING_PREFIX = 4


def decoding_direction(rows: list[dict]) -> dict:
    """Which way the table is read, for complete remapped responses: final answers equal to each
    whole-procedure reading (decode/encode), and operands whose first four decoded digits, read
    backwards or correctly, appear in the visible working."""
    by = defaultdict(lambda: {"responses": 0, "answers": dict.fromkeys(READINGS, 0), "operands": 0,
                              "working_backwards": 0, "working_correct": 0})
    for r in rows:
        s = score(r)
        if r["condition"] != "remapped" or s["censored"]:
            continue
        f = r["output_map"]
        inv = {v: k for k, v in f.items()}
        maps = {"correct": inv, "backwards": f}
        out = by[r["digits"]]
        out["responses"] += 1
        for reading in READINGS:
            dec, enc = reading.split("/")
            total = sum(int("".join(maps[dec][c] for c in x)) for x in r["shown"])
            out["answers"][reading] += s["answer"] == "".join((f if enc == "correct" else inv)[c] for c in str(total))
        text = re.sub(r"[\s,]", "", s["content"])
        for x in r["shown"]:
            out["operands"] += 1
            out["working_backwards"] += "".join(f[c] for c in x[:WORKING_PREFIX]) in text
            out["working_correct"] += "".join(inv[c] for c in x[:WORKING_PREFIX]) in text
    return {str(d): v for d, v in sorted(by.items())}


def paired_vs(rows_a: list[dict], rows_b: list[dict], arm: str) -> dict:
    """One arm of two models on the same prompts, complete in both."""
    a = {r["pair_id"]: score(r) for r in rows_a if r["condition"] == arm}
    b = {r["pair_id"]: score(r) for r in rows_b if r["condition"] == arm}
    keys = [k for k in a if k in b and not a[k]["censored"] and not b[k]["censored"]]
    both = sum(a[k]["correct"] and b[k]["correct"] for k in keys)
    only_a = sum(a[k]["correct"] and not b[k]["correct"] for k in keys)
    only_b = sum(b[k]["correct"] and not a[k]["correct"] for k in keys)
    return {"n": len(keys), "both_correct": both, "only_model": only_a, "only_reference": only_b,
            "both_wrong": len(keys) - both - only_a - only_b,
            "identical_answers": sum(a[k]["answer"] == b[k]["answer"] for k in keys),
            "exact_mcnemar_p": exact_mcnemar_p(only_a, only_b) if keys else None}


def repeats(rows: list[dict]) -> list[dict]:
    """The five 120-digit prompts sent to GPT-6.1 four times per arm."""
    calls = defaultdict(dict)
    for r in rows:
        if r["digits"] == 120 and r["index"] < 5:
            calls[r["pair_id"], r["condition"]][r["repeat"]] = r
    out = []
    for (_, arm), trials in sorted(calls.items()):
        scores = [score(trials[i]) for i in sorted(trials)]
        valid = [s for s in scores if not s["censored"]]
        out.append({"index": trials[0]["index"], "condition": arm,
                    "pattern": "".join("X" if s["censored"] else "C" if s["correct"] else "W" for s in scores),
                    "distinct_answers": len({s["answer"] for s in valid})})
    return sorted(out, key=lambda i: (i["index"], i["condition"]))


def summary() -> dict:
    runs = {label: [r for r in load(label) if r["repeat"] == 0] for label in [*NAMES]}
    reference = per_length(runs[REFERENCE])
    same_route = per_length(runs[SAME_ROUTE])
    out = {"models": {}}
    for label in NAMES:
        points = {}
        for digits, rows in per_length(runs[label]).items():
            point = {"digits": digits, **summarize(rows)}
            a = point["arms"]
            point["resource_limited"] = point["pairs_censored"] / 50 > 0.05
            point["floor"] = all(x["accuracy"] is not None and x["accuracy"] <= FLOOR for x in a.values())
            point["gap"] = None if point["floor"] else a["remapped"]["accuracy"] - a["regular"]["accuracy"]
            if point["floor"]:
                point["exact_mcnemar_p"] = None
            if label != REFERENCE:
                point["vs_reference"] = {arm: paired_vs(rows, reference[digits], arm) for arm in ARMS}
            if label == "gpt-6.2-sol" and digits in same_route:
                point["vs_same_route"] = {arm: paired_vs(rows, same_route[digits], arm) for arm in ARMS}
            points[digits] = point
        tested = [d for d, p in points.items() if p["exact_mcnemar_p"] is not None]
        for d, h in zip(tested, holm([points[d]["exact_mcnemar_p"] for d in tested])):
            points[d]["holm_p_model"] = h
        out["models"][label] = {"points": {str(d): p for d, p in points.items()},
                                "errors_remapped": decode_errors(runs[label]),
                                "decoding_direction": decoding_direction(runs[label])}
    out["repeats"] = repeats(load(REFERENCE))
    return out


# --- report ----------------------------------------------------------------------------------

def _p(x) -> str:
    return "–" if x is None else f"{x:.2g}"


def _acc(a: dict) -> str:
    return "–" if a["accuracy"] is None else f"{100 * a['accuracy']:.0f} [{100 * a['wilson95'][0]:.0f}, {100 * a['wilson95'][1]:.0f}]"


def report(s: dict) -> str:
    models = s["models"]
    L = ["# Stress test", "",
         "Long addition, 50 pairs per operand length; accuracy over complete pairs with 95% Wilson intervals. Gap = "
         "remapped − regular; exact McNemar p, Holm over the tested lengths of each model; floor = both arms ≤ 10%.", "",
         "| Model | Digits | Remapped % | Regular % | Gap (pp) | p / Holm p | Usable pairs |", "|---|---:|---:|---:|---:|---:|---:|"]
    for label, m in models.items():
        for d, p in m["points"].items():
            gap = "floor" if p["floor"] else f"{100 * p['gap']:+.0f}"
            L.append(f"| {NAMES[label]} | {d} | {_acc(p['arms']['remapped'])} | {_acc(p['arms']['regular'])} | {gap} | "
                     f"{_p(p['exact_mcnemar_p'])} / {_p(p.get('holm_p_model'))} | {p['pairs_usable']} |")
    L += ["", "## Wrong remapped answers", "",
          "Complete responses, all lengths. Adjacent value: the decoded digit is the correct one ± 1 (a carry error); "
          "encoded backwards: the written symbol is the correct digit encoded through the table read backwards. Chance "
          "for a random wrong digit: about 22% and 11%.", "",
          "| Model | Wrong | No numeral | Other length | Same length | Wrong positions 1 / 2 / 3 / 4+ | Wrong digits | "
          "Adjacent value % | Encoded backwards % |", "|---|---:|---:|---:|---:|---|---:|---:|---:|"]
    for label in (m["label"] for m in MODELS):
        e = models[label]["errors_remapped"]
        digits = sum(e["digits"].values())
        wp = e["wrong_positions"]
        L.append(f"| {NAMES[label]} | {e['wrong']} | {e['no_answer']} | {e['length_mismatch']} | {e['length_match']} | "
                 + " / ".join(str(wp.get(x, 0)) for x in ("1", "2", "3", "4+")) + f" | {digits} | "
                 f"{100 * (e['digits']['carry_like'] + e['digits']['both']) / digits:.0f} | "
                 f"{100 * (e['digits']['backwards'] + e['digits']['both']) / digits:.0f} |")
    L += ["", "## Direction of the table lookup (GPT-4o, GPT-4.1)", "",
          "Complete remapped responses: final answers equal to the answer of backwards decoding (or of another "
          f"reading), and operands whose first {WORKING_PREFIX} decoded digits appear in the visible working.", "",
          "| Model | Digits | Responses | Answer of backwards decoding | Answer of another reading | Operands | "
          "Working decodes backwards | Working decodes correctly |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for label in ("gpt-4o", "gpt-4.1"):
        for d, v in models[label]["decoding_direction"].items():
            other = sum(n for r, n in v["answers"].items() if r != "backwards/correct")
            L.append(f"| {NAMES[label]} | {d} | {v['responses']} | {v['answers']['backwards/correct']} | {other} | "
                     f"{v['operands']} | {v['working_backwards']} | {v['working_correct']} |")
    L += ["", "## GPT-6.2 against GPT-6.1", "", "Same prompts; exact McNemar, unadjusted.", "",
          "| GPT-6.1 run | Digits | Arm | Both | GPT-6.2 only | GPT-6.1 only | Neither | p |", "|---|---:|---|---:|---:|---:|---:|---:|"]
    for key, route in (("vs_reference", "Azure"), ("vs_same_route", "OpenRouter")):
        for d, p in models["gpt-6.2-sol"]["points"].items():
            for arm in ARMS[::-1] if key in p else ():
                v = p[key][arm]
                L.append(f"| {route} | {d} | {arm} | {v['both_correct']} | {v['only_model']} | {v['only_reference']} | "
                         f"{v['both_wrong']} | {_p(v['exact_mcnemar_p'])} |")
    lengths = sorted({int(d) for m in models.values() for d in m["points"]})
    L += ["", "## Output tokens per response (mean)", "",
          "| Model | Arm | " + " | ".join(map(str, lengths)) + " | Max |", "|---|---|" + "---:|" * (len(lengths) + 1)]
    for label in [m["label"] for m in MODELS] + [SAME_ROUTE]:
        pts = models[label]["points"]
        for arm in ARMS[::-1]:
            cells = [f"{pts[str(d)]['arms'][arm]['completion_tokens']['mean']:,.0f}" if str(d) in pts else "–" for d in lengths]
            top = max(p["arms"][arm]["completion_tokens"]["max"] for p in pts.values())
            L.append(f"| {NAMES[label]} | {arm} | " + " | ".join(cells) + f" | {top:,} |")
    lost = sum(p["arms"][arm][k] for m in models.values() for p in m["points"].values() for arm in ARMS
               for k in ("cutoff", "empty"))
    L += ["", f"Cut-off or empty responses: {lost}.", "", "## Repeated prompts (GPT-6.1)", "",
          "Five 120-digit problems, four calls per prompt, the reported call first. C correct, W wrong, X incomplete.", "",
          "| Problem | Arm | Outcomes | Distinct answers |", "|---:|---|---|---:|"]
    for r in s["repeats"]:
        L.append(f"| {r['index'] + 1} | {r['condition']} | {r['pattern']} | {r['distinct_answers']} |")
    return "\n".join(L) + "\n"


# --- figures ---------------------------------------------------------------------------------

def _log_axis(ax, xlabel: str) -> None:
    ax.set_xscale("log")
    ax.set_xticks([4, 20, 60, 120, 240])
    ax.set_xticklabels(["4", "20", "60", "120", "240"])
    ax.minorticks_off()
    ax.set(xlabel=xlabel, ylim=(-3, 104))
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.2)


def _errorbar(ax, pts, arm, x_scale=1.0, **style):
    pts = [p for p in pts if p["arms"][arm]["accuracy"] is not None]
    ys = [100 * p["arms"][arm]["accuracy"] for p in pts]
    lo = [max(0, y - 100 * p["arms"][arm]["wilson95"][0]) for p, y in zip(pts, ys)]
    hi = [max(0, 100 * p["arms"][arm]["wilson95"][1] - y) for p, y in zip(pts, ys)]
    ax.errorbar([p["digits"] * x_scale for p in pts], ys, yerr=[lo, hi], capsize=3, elinewidth=1, **style)


def plot_models(s: dict) -> None:
    """Accuracy against length, all models in one panel per arm (points dodged on the log axis)."""
    plt = pyplot()
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.0), sharey=True)
    dodge = {m["label"]: 1.07 ** (i - (len(MODELS) - 1) / 2) for i, m in enumerate(MODELS)}
    for ax, arm, title in ((axes[0], "remapped", "Remapped digits"), (axes[1], "regular", "Conventional twin")):
        for meta in MODELS:
            _errorbar(ax, s["models"][meta["label"]]["points"].values(), arm, dodge[meta["label"]], color=meta["color"],
                      marker=meta["marker"], markersize=6, linewidth=1.6, markerfacecolor=meta["color"], label=meta["name"])
        _log_axis(ax, "Digits per operand (base 10)")
        ax.set_title(title, fontsize=10)
    axes[0].set_ylabel("Exact-match accuracy (%)")
    handles, labels = axes[1].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=len(labels), frameon=False, fontsize=8, bbox_to_anchor=(0.5, 0.0))
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    _save(fig, "stress-cross-model.pdf")


def plot_by_model(s: dict) -> None:
    """One panel per model: remapped against regular on the same pairs."""
    plt = pyplot()
    from matplotlib.lines import Line2D

    arms = (("regular", "Conventional twin", "#555555", "s"), ("remapped", "Remapped digits", "#1769AA", "o"))
    ncols = -(-len(MODELS) // 2)
    fig, axes = plt.subplots(2, ncols, figsize=(3.2 * ncols, 3.3 * 2 + 0.3), sharey=True, squeeze=False)
    for ax in axes.flat[len(MODELS):]:
        ax.set_visible(False)
    for ax, meta in zip(axes.flat, MODELS):
        points = s["models"][meta["label"]]["points"]
        for arm, _, color, marker in arms:
            _errorbar(ax, points.values(), arm, color=color, marker=marker, markersize=6, linewidth=1.6,
                      markerfacecolor=color)
        for p in points.values():
            if p["floor"]:
                ax.annotate("floor", (p["digits"], 21), ha="center", fontsize=7, color="#555555")
        _log_axis(ax, "Digits per operand")
        month = datetime.date.fromisoformat(meta["released"]).strftime("%b %Y")
        ax.set_title(f"{meta['name']} ({month})", fontsize=10)
    for row in axes:
        row[0].set_ylabel("Exact-match accuracy (%)")
    handles = [Line2D([], [], color=c, marker=m, linewidth=1.6, label=label) for _, label, c, m in arms[::-1]]
    fig.legend(handles=handles, loc="lower center", ncol=len(handles), frameon=False, fontsize=8, bbox_to_anchor=(0.5, 0.0))
    fig.tight_layout(rect=(0, 0.09 / 2, 1, 1))
    _save(fig, "stress-cross-model-by-model.pdf")


def _save(fig, name: str) -> None:
    path = RESULTS / "figures" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=180, metadata={"CreationDate": None})
    pyplot().close(fig)
    print(path)


def main() -> None:
    s = summary()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(s, indent=1) + "\n")
    write(OUT / "report.md", report(s))
    plot_models(s)
    plot_by_model(s)


if __name__ == "__main__":
    main()
