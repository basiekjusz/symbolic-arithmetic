"""Input/output experiment (Chapter 5): which conversion of the remapped notation is costly.

    uv run python -m symarith.analysis.io

Conditions A (Regular), B (Input), C (Output), D (Digit) and the controls DEC (decode a numeral),
DEC_expr (decode an expression) and ENC (encode a numeral). Costs are paired against A on the same
problems (exact McNemar; Holm over the nine pooled tests). The interaction A - B - C + D has a
problem-level bootstrap interval. The flipped-table run is compared item by item with the benchmark
table. Writes results/io/report.md, results/io/examples.md and the figures io-conditions and io-flip.
"""

from __future__ import annotations

import json
import random
import re
from collections import Counter

from symarith.analysis.common import (INK, MUTED, RESULTS, accuracy, fmt_p, holm, paired, pyplot, responses, save,
                                      style, write)

OUT = RESULTS / "io"
FIGURES = RESULTS / "figures"
MODELS = {"qwen3.5-9b": "Qwen3.5-9B", "qwen3.5-27b": "Qwen3.5-27B", "deepseek-v4-pro-deepinfra": "DeepSeek V4 Pro"}
FLIPPED_MODELS = ("qwen3.5-9b", "qwen3.5-27b")
TASKS = ("A", "B", "C", "D", "DEC", "DEC_expr", "ENC")
NAMES = {"A": "Regular", "B": "Input", "C": "Output", "D": "Digit", "DEC": "Decode-numeral",
         "DEC_expr": "Decode-expression", "ENC": "Encode-numeral"}
BASES = (10, 36)
BOOTSTRAP_SEED, BOOTSTRAP_REPS = 20261014, 10_000
MIN_REVERSED = 3


def symbol_accuracy(predicted: str, answer: str, operation: str) -> float:
    """Share of answer symbols reproduced, right-aligned per numeral (per operand for an expression;
    a prediction without the operator counts as its first operand only)."""
    if operation in answer[1:]:
        targets = answer.split(operation, 1)
        parts = predicted.split(operation, 1) if operation in predicted[1:] else [predicted, ""]
    else:
        targets, parts = [answer], [predicted]
    hits = sum(sum(p == t for p, t in zip(part[-len(target):].rjust(len(target)), target))
               for part, target in zip(parts, targets))
    return hits / sum(len(t) for t in targets)


def misreading(row: dict) -> str:
    """The named misreading a wrong answer matches (``other`` if none, ``ambiguous`` if several)."""
    labels = [label for label, value in row["predictions"].items() if value == row["extracted"]]
    return labels[0] if len(labels) == 1 else ("ambiguous" if labels else "other")


def cell(rows: list[dict]) -> dict:
    return {**accuracy(rows), "invalid": sum(r["invalid"] for r in rows), "empty": sum(r["empty"] for r in rows),
            "cut_off": sum(r["finish_reason"] == "length" for r in rows),
            "symbol_accuracy": sum(r["symbol_accuracy"] for r in rows) / len(rows)}


def outcomes(rows: list[dict], task: str) -> dict[int, bool]:
    return {r["problem_id"]: r["correct"] for r in rows if r["task"] == task}


def interaction(cells: dict[str, dict[int, bool]], problems: list[int]) -> float:
    k = {c: sum(cells[c][p] for p in problems) for c in "ABCD"}
    return (k["A"] - k["B"] - k["C"] + k["D"]) / len(problems)


def interaction_with_ci(rows: list[dict]) -> dict:
    cells = {c: outcomes(rows, c) for c in "ABCD"}
    problems = sorted(cells["A"])
    rng = random.Random(BOOTSTRAP_SEED)
    draws = sorted(interaction(cells, rng.choices(problems, k=len(problems))) for _ in range(BOOTSTRAP_REPS))
    return {"value": interaction(cells, problems),
            "ci": [draws[int(0.025 * len(draws))], draws[int(0.975 * len(draws)) - 1]]}


def contrast(rows: list[dict], task: str) -> dict:
    a, b = outcomes(rows, "A"), outcomes(rows, task)
    return paired([(a[p], b[p]) for p in sorted(a.keys() & b.keys())])


def load(experiment: str, model: str) -> list[dict]:
    rows = responses(experiment, model)
    for r in rows:
        r["symbol_accuracy"] = symbol_accuracy(r["extracted"], r["answer"], r["operation"])
        r["misreading"] = None if r["correct"] else misreading(r)
    return rows


def analyse(rows: list[dict]) -> dict:
    tasks = [t for t in TASKS if any(r["task"] == t for r in rows)]
    out = {}
    for scope, scoped in (("pooled", rows), *((f"base {b}", [r for r in rows if r["base"] == b]) for b in BASES)):
        out[scope] = {
            "cells": {t: cell([r for r in scoped if r["task"] == t]) for t in tasks},
            "costs": {t: contrast(scoped, t) for t in "BCD"},
            "interaction": interaction_with_ci(scoped),
            "misreadings": {t: dict(Counter(r["misreading"] for r in scoped if r["task"] == t and not r["correct"]))
                            for t in tasks},
        }
    return out


# --- writing out the reversed table ----------------------------------------------------------

_STRIP = re.compile(r"[$`*]|\\text\{|\\mathbf\{|\\mathrm\{|\\textbf\{|[{}]")
_ARROWS = re.compile(r"\\to\b|\\rightarrow\b|\\mapsto\b|→|⟶|->|=>|\bmaps?\s+to\b|\bbecomes\b", re.I)
_WORDS = re.compile(r"\b(?:ordinary|displayed|digit|symbol|value|the|an?)\b", re.I)
_PAIR = re.compile(r"(?<![0-9A-Za-z])([0-9A-Z])\s*[:,]?\s*->\s*([0-9A-Z])(?![0-9A-Za-z])")


def reversed_table(row: dict, flipped: bool) -> bool:
    """The response writes at least three distinct single-symbol pairs ``x -> y`` of the mapping in
    the direction opposite to the prompt's table."""
    text = _WORDS.sub(" ", _ARROWS.sub(" -> ", _STRIP.sub(" ", row["response"])))
    mapping = row["digit_mapping"]
    inverse = {v: k for k, v in mapping.items()}
    pairs = set(_PAIR.findall(text))
    if flipped:
        return sum(mapping.get(x) == y for x, y in pairs) >= MIN_REVERSED
    return sum(mapping.get(x) != y and inverse.get(x) == y for x, y in pairs) >= MIN_REVERSED


def strategy(runs: dict) -> dict:
    out = {}
    for (experiment, model), rows in runs.items():
        if model not in FLIPPED_MODELS:
            continue
        for r in rows:
            if r["task"] in ("B", "C", "D", "DEC", "ENC"):
                key = f"{model}|{experiment}|{r['task']}|{r['base']}"
                flag = "reversed" if reversed_table(r, experiment == "io_flipped") else "no_reversed"
                out.setdefault(key, Counter())[f"{flag}/{'correct' if r['correct'] else 'wrong'}"] += 1
    return {k: dict(v) for k, v in out.items()}


# --- report ----------------------------------------------------------------------------------

def report(results: dict, adjusted: dict, flip: dict, strategy_counts: dict) -> str:
    md = ["# Input/output experiment", "",
          "240 problems (120 each at bases 10 and 36; DeepSeek V4 Pro: the first 60 per base). Decode-numeral "
          "counts both operands of every problem.", "", "## Accuracy (%), pooled", "",
          "| Model | " + " | ".join(NAMES[t] for t in TASKS) + " |", "|---|" + "---:|" * len(TASKS)]
    for m, r in results.items():
        cells = r["pooled"]["cells"]
        md.append(f"| {MODELS[m]} | " + " | ".join(f"{100 * cells[t]['accuracy']:.0f}" for t in TASKS) + " |")
    md += ["", "## Paired costs against Regular (pp)", "",
           "Exact McNemar p; **bold**: significant after Holm over the nine pooled tests. Interaction "
           "A − B − C + D with a 95% problem-level bootstrap interval.", "",
           "| Model | Scope | Input | Output | Digit | Interaction |", "|---|---|---:|---:|---:|---:|"]
    for m, r in results.items():
        for scope, s in r.items():
            cells = []
            for t in "BCD":
                c = s["costs"][t]
                value = f"{100 * c['difference']:+.1f}"
                if scope == "pooled":
                    value = (f"**{value}**" if adjusted[m, t] < 0.05 else value) + f" (p={fmt_p(c['p'])})"
                cells.append(value)
            i = s["interaction"]
            md.append(f"| {MODELS[m]} | {scope} | " + " | ".join(cells)
                      + f" | {100 * i['value']:+.1f} [{100 * i['ci'][0]:+.1f}, {100 * i['ci'][1]:+.1f}] |")
    md += ["", "## Per base", "", "Correct of n (%); cut off at the token limit / empty / invalid.", "",
           "| Model | Base | " + " | ".join(NAMES[t] for t in TASKS) + " |", "|---|---|" + "---:|" * len(TASKS)]
    for m, r in results.items():
        for b in BASES:
            cells = r[f"base {b}"]["cells"]
            md.append(f"| {MODELS[m]} | {b} | " + " | ".join(
                f"{c['correct']}/{c['n']} ({100 * c['accuracy']:.0f}%); {c['cut_off']}/{c['empty']}/{c['invalid']}"
                for c in (cells[t] for t in TASKS)) + " |")
    md += ["", "## Controls: share of digits written correctly", "",
           "| Model | Decode-numeral | Decode-expression | Encode-numeral |", "|---|---:|---:|---:|"]
    for m, r in results.items():
        cells = r["pooled"]["cells"]
        md.append(f"| {MODELS[m]} | " + " | ".join(f"{100 * cells[t]['symbol_accuracy']:.1f}%"
                                                  for t in ("DEC", "DEC_expr", "ENC")) + " |")
    md += ["", "## Wrong answers by named misreading", "",
           "`decode=ok|none|backwards|spurious, encode=…`; controls: `copy`, `backwards`, `computed` (the "
           "expression was evaluated). `other`: no named misreading.", ""]
    for m, r in results.items():
        md += [f"**{MODELS[m]}**", ""]
        for t in TASKS:
            parts = []
            for scope in ("pooled", *(f"base {b}" for b in BASES)):
                counts = r[scope]["misreadings"][t]
                if counts:
                    parts.append(f"{scope}: " + ", ".join(f"`{k}` {v}" for k, v in sorted(counts.items(), key=lambda kv: -kv[1])))
            if parts:
                md.append(f"- {NAMES[t]}: " + "; ".join(parts))
        md.append("")
    md += ["## Flipped table", "",
           "Same items and mappings with the table written DISPLAYED -> ORDINARY; pooled accuracy and the "
           "exact McNemar p of the paired change.", "",
           "| Model | " + " | ".join(NAMES[t] for t in ("A", "B", "C", "D", "DEC", "ENC")) + " |", "|---|" + "---:|" * 6]
    for m, changes in flip.items():
        md.append(f"| {MODELS[m]} | " + " | ".join(
            f"{100 * c['a_correct'] / c['n']:.0f}% → {100 * c['b_correct'] / c['n']:.0f}% (p={fmt_p(c['p'])})"
            for c in changes.values()) + " |")
    md += ["", "## Writing out the reversed table", "",
           f"Responses with at least {MIN_REVERSED} distinct single-symbol pairs `x -> y` in the direction "
           "opposite to the prompt's table.", "",
           "| Model | Table | Condition | Base | Reversed among correct | Reversed among wrong |", "|---|---|---|---:|---:|---:|"]
    for key, c in strategy_counts.items():
        model, experiment, task, base = key.split("|")
        correct = c.get("reversed/correct", 0), c.get("reversed/correct", 0) + c.get("no_reversed/correct", 0)
        wrong = c.get("reversed/wrong", 0), c.get("reversed/wrong", 0) + c.get("no_reversed/wrong", 0)
        md.append(f"| {MODELS[model]} | {'flipped' if experiment == 'io_flipped' else 'benchmark'} | {NAMES[task]} | "
                  f"{base} | {correct[0]} / {correct[1]} | {wrong[0]} / {wrong[1]} |")
    return "\n".join(md) + "\n"


# (title, experiment, model, task, base, criterion): the first problem that meets the criterion.
EXAMPLES = [
    ("Qwen3.5-27B writes the reversed table and decodes correctly (benchmark table, Input, base 10)",
     "io", "qwen3.5-27b", "B", 10, lambda r: r["correct"] and r["reversed"]),
    ("Qwen3.5-27B fails Digit at base 10 (benchmark table)", "io", "qwen3.5-27b", "D", 10, lambda r: not r["correct"]),
    ("Qwen3.5-27B applies the flipped table as written when encoding (flipped table, Output, base 10)",
     "io_flipped", "qwen3.5-27b", "C", 10, lambda r: not r["correct"] and not r["reversed"]),
    ("Qwen3.5-27B writes the reversed table before encoding (flipped table, Digit, base 10)",
     "io_flipped", "qwen3.5-27b", "D", 10, lambda r: r["correct"] and r["reversed"]),
    ("Qwen3.5-9B reads a bare numeral backwards (benchmark table, Decode-numeral, base 10)",
     "io", "qwen3.5-9b", "DEC", 10, lambda r: r["extracted"] == r["predictions"].get("backwards")),
]


def examples(runs: dict) -> str:
    md = ["# Example responses", "", "Each example is the first problem meeting its criterion; responses verbatim.", ""]
    for heading, experiment, model, task, base, criterion in EXAMPLES:
        rows = sorted((r for r in runs[experiment, model] if r["task"] == task and r["base"] == base),
                      key=lambda r: r["problem_id"])
        for r in rows:
            r["reversed"] = reversed_table(r, experiment == "io_flipped")
        pick = next(r for r in rows if criterion(r))
        md += [f"## {heading}", "",
               f"Problem {pick['problem_id']}, shown `{pick['shown']}`, target `{pick['answer']}`, answer "
               f"`{pick['extracted']}` ({'correct' if pick['correct'] else 'wrong'}).", "",
               "<details><summary>Prompt</summary>", "", "```text", pick["prompt"], "```", "", "</details>", "",
               "```text", pick["response"].strip(), "```", ""]
    return "\n".join(md)


# --- figures ---------------------------------------------------------------------------------

COLORS = {"A": "#2a78d6", "B": "#7b5cc4", "C": "#1a9e9e", "D": "#eb6834", "DEC": "#8f8d87", "DEC_expr": "#b9b7b1",
          "ENC": "#5f5d58"}
HATCHES = {"A": "", "B": "//", "C": "\\\\", "D": "..", "DEC": "", "DEC_expr": "", "ENC": ""}
LABELS = {"A": "Reg.", "B": "Input", "C": "Output", "D": "Digit", "DEC": "Dec.\nnum.", "DEC_expr": "Dec.\nexpr.",
          "ENC": "Enc.\nnum."}
SHORT = {**LABELS, "A": "Reg", "B": "In", "C": "Out", "D": "Dig"}
LEGEND = {"A": "Regular: conventional in, conventional out", "B": "Input: remapped in, conventional out",
          "C": "Output: conventional in, remapped out", "D": "Digit: remapped in, remapped out",
          "DEC": "Decode numeral", "DEC_expr": "Decode expression", "ENC": "Encode numeral"}
FIGURE_TITLES = {**MODELS, "deepseek-v4-pro-deepinfra": "DeepSeek-V4-Pro"}


def _bar(axis, x, c, task, width, hatch=None, alpha=1.0) -> None:
    value, (low, high) = c["accuracy"], c["wilson_95"]
    axis.bar(x, 100 * value, width, color=COLORS[task], edgecolor="white", alpha=alpha,
             hatch=HATCHES[task] if hatch is None else hatch, linewidth=0.6, zorder=2)
    axis.errorbar(x, 100 * value, yerr=[[max(0.0, 100 * (value - low))], [max(0.0, 100 * (high - value))]],
                  fmt="none", ecolor=INK, elinewidth=0.8, capsize=1.6, zorder=3)


def plot_conditions(results: dict) -> None:
    plt = pyplot()
    from matplotlib.patches import Patch

    figure, axes = plt.subplots(2, len(results), figsize=(6.3, 4.6), sharey=True)
    xs = [0, 1, 2, 3, 4.9, 6.2, 7.5]
    for c, (model, result) in enumerate(results.items()):
        for r, base in enumerate(BASES):
            axis = axes[r][c]
            cells = result[f"base {base}"]["cells"]
            for x, task in zip(xs, TASKS):
                _bar(axis, x, cells[task], task, 0.82)
            style(axis)
            axis.set_xticks(xs, [SHORT[t] for t in TASKS], fontsize=6, color=INK)
            axis.set_title(f"{FIGURE_TITLES[model]}, base {base} (n = {cells['A']['n']})", fontsize=8, color=INK, pad=4)
            if c == 0:
                axis.set_ylabel("Exact match (%)", color=MUTED, fontsize=8)
    handles = [Patch(facecolor=COLORS[t], edgecolor="white", hatch=HATCHES[t], label=LEGEND[t]) for t in TASKS]
    figure.tight_layout(rect=(0, 0, 1, 0.86), h_pad=1.2)
    figure.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False,
                  fontsize=7, labelcolor=INK, handlelength=1.6, columnspacing=1.0)
    save(figure, FIGURES / "io-conditions.pdf")


def plot_flip(results: dict, flipped: dict) -> None:
    plt = pyplot()
    from matplotlib.patches import Patch

    tasks = ("A", "B", "C", "D", "DEC", "ENC")
    figure, axes = plt.subplots(1, len(flipped), figsize=(6.3, 2.6), sharey=True)
    width = 0.38
    for axis, model in zip(axes, flipped):
        benchmark, mirrored = results[model]["pooled"]["cells"], flipped[model]["pooled"]["cells"]
        for i, task in enumerate(tasks):
            _bar(axis, i - width / 2, benchmark[task], task, width * 0.94, hatch="")
            _bar(axis, i + width / 2, mirrored[task], task, width * 0.94, hatch="////", alpha=0.55)
        style(axis)
        axis.set_xticks(range(len(tasks)), [LABELS[t] for t in tasks], fontsize=7, color=INK)
        axis.set_title(f"{FIGURE_TITLES[model]} (n = {benchmark['A']['n']} per condition)", fontsize=8, color=INK, pad=4)
    axes[0].set_ylabel("Exact match (%)", color=MUTED, fontsize=8)
    handles = [Patch(facecolor="#8f8d87", edgecolor="white", label="Benchmark table (conventional → displayed)"),
               Patch(facecolor="#8f8d87", edgecolor="white", hatch="////", alpha=0.55,
                     label="Flipped table (displayed → conventional)")]
    figure.tight_layout(rect=(0, 0, 1, 0.86))
    figure.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False,
                  fontsize=7.5, labelcolor=INK, handlelength=1.8, columnspacing=1.4)
    save(figure, FIGURES / "io-flip.pdf")


def main() -> None:
    runs = {("io", m): load("io", m) for m in MODELS}
    runs |= {("io_flipped", m): load("io_flipped", m) for m in FLIPPED_MODELS}
    results = {m: analyse(runs["io", m]) for m in MODELS}
    flipped = {m: analyse(runs["io_flipped", m]) for m in FLIPPED_MODELS}
    keys = [(m, t) for m in MODELS for t in "BCD"]
    adjusted = dict(zip(keys, holm([results[m]["pooled"]["costs"][t]["p"] for m, t in keys])))
    flip = {}
    for m in FLIPPED_MODELS:
        # Item-level: the flipped ids are the benchmark ids with "io-flipped" for "io".
        before = {r["id"].removeprefix("io-"): r["correct"] for r in runs["io", m]}
        flip[m] = {t: paired([(before[r["id"].removeprefix("io-flipped-")], r["correct"])
                              for r in runs["io_flipped", m] if r["task"] == t])
                   for t in ("A", "B", "C", "D", "DEC", "ENC")}
    counts = strategy(runs)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "analysis.json").write_text(json.dumps({"benchmark": results, "flipped": flipped, "flip_changes": flip,
                                                   "reversed_table": counts}, indent=1) + "\n")
    write(OUT / "report.md", report(results, adjusted, flip, counts))
    write(OUT / "examples.md", examples(runs))
    plot_conditions(results)
    plot_flip(results, flipped)


if __name__ == "__main__":
    main()
