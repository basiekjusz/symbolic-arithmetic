"""Main evaluation (Chapter 4 and Appendix): accuracy, paired costs, lost responses, breakdowns.

    uv run python -m symarith.analysis.main

Writes results/main/report.md, results/main/accuracy.csv and the figures main-by-condition,
main-breakdown-cost, main-timeline and main-by-base (results/figures/). Costs are paired changes on
the same 300 problems, tested with the exact McNemar test; the four tests of every model
(each remapping vs. regular, both vs. digit) are Holm-adjusted as one family over all models.
"""

from __future__ import annotations

import csv
import json
from datetime import date

from symarith.analysis.common import (CONDITION_TITLES, CONDITIONS, GRID, INK, MAIN_MODELS, MODELS, MUTED, RESULTS,
                                      RUNS, accuracy, bar, by_problem, condition_legend, fmt_p, holm, paired, pyplot,
                                      responses, save, style, title, write)
from symarith.notation import BASES, OPERATIONS

OUT = RESULTS / "main"
FIGURES = RESULTS / "figures"
MAPPED = CONDITIONS[1:]
TESTS = (("regular", "operator"), ("regular", "digit"), ("regular", "both"), ("digit", "both"))
TEST_TITLES = {("regular", "operator"): "Operator", ("regular", "digit"): "Digit", ("regular", "both"): "Both",
               ("digit", "both"): "Both vs. digit"}
LENGTHS = (2, 3, 4)
ALPHA = 0.05


def analyse(model: str, unmatched: list[dict]) -> dict:
    rows = responses("main", model)
    problems = by_problem(rows)
    assert len(rows) == 1200 and all(len(p) == 4 for p in problems.values())

    def cost(a: str, b: str, keep=lambda p: True) -> dict:
        return paired([(p[a]["correct"], p[b]["correct"]) for p in problems.values() if keep(p)])

    out = {
        "by_condition": {c: accuracy([r for r in rows if r["condition"] == c]) for c in CONDITIONS},
        "tests": {f"{a}->{b}": cost(a, b) for a, b in TESTS},
        "invalid": sum(r["invalid"] for r in rows),
    }
    for field, levels in (("base", BASES), ("operation", OPERATIONS), ("digit_count", LENGTHS)):
        out[f"by_{field}"] = {str(v): {c: accuracy([r for r in rows if r["condition"] == c and r[field] == v])
                                       for c in CONDITIONS} for v in levels}
        out[f"cost_by_{field}"] = {str(v): {c: cost("regular", c, lambda p, v=v: p["regular"][field] == v)
                                            for c in MAPPED} for v in levels}
    out["operator_vs_both"] = cost("operator", "both")

    # Lost responses. A sidecar record that several responses could match is counted as cut off,
    # with the number still scored correct given as a range over the candidates.
    by_id = {r["id"]: r for r in rows}
    reasons = {reason: [r for r in rows if r["finish_reason"] == reason]
               for reason in ("length", "content_filter", "error")}
    low = high = sum(r["correct"] for r in reasons["length"])
    ambiguous = 0
    for group in unmatched:
        flags = sorted(by_id[i]["correct"] for i in group["candidates"])
        ambiguous += group["records"]
        low += sum(flags[:group["records"]])
        high += sum(flags[-group["records"]:])
    out["lost"] = {"cut_off": len(reasons["length"]) + ambiguous, "cut_off_correct": [low, high],
                   "filtered": len(reasons["content_filter"]), "empty": sum(r["empty"] for r in rows),
                   "error": len(reasons["error"])}

    # Sensitivity: costs on the problems where neither paired response was cut off, filtered or empty.
    def lost(r: dict) -> bool:
        return r["finish_reason"] in ("length", "content_filter") or r["empty"]
    out["without_lost"] = {c: cost("regular", c, lambda p, c=c: not lost(p["regular"]) and not lost(p[c]))
                           for c in MAPPED}
    return out


def holm_family(analyses: dict) -> dict[tuple[str, str], float]:
    keys = [(m, f"{a}->{b}") for m in analyses for a, b in TESTS]
    return dict(zip(keys, holm([analyses[m]["tests"][t]["p"] for m, t in keys])))


def order(analyses: dict) -> list[str]:
    """Models by pooled digit-remapping accuracy, best first: the order of every table and figure."""
    return sorted(analyses, key=lambda m: -analyses[m]["by_condition"]["digit"]["accuracy"])


def release(model: str) -> date:
    return date.fromisoformat(MODELS[model][4])


def pct(cell: dict) -> str:
    return f"{100 * cell['accuracy']:.1f}"


def report(analyses: dict, adjusted: dict) -> str:
    models = order(analyses)
    reasoning = {"none": "no reasoning mode", "off": "off", "on": "on", "default": "default"}
    md = ["# Main evaluation", "",
          "300 problems per condition and model (60 per base, 75 per operation, 100 per operand length).", "",
          "## Models", "", "| Model | Developer | Weights | Released | Reasoning | Release source |",
          "|---|---|---|---|---|---|"]
    for m in sorted(analyses, key=lambda m: (release(m), m)):
        name, developer, weights, mode, released, source = MODELS[m]
        md.append(f"| {name} | {developer} | {weights} | {released} | {reasoning[mode]} | <{source}> |")

    md += ["", "## Accuracy (%)", "", "| Model | " + " | ".join(CONDITION_TITLES[c] for c in CONDITIONS) + " |",
           "|---|" + "---:|" * 4]
    for m in models:
        md.append(f"| {title(m)} | " + " | ".join(pct(analyses[m]["by_condition"][c]) for c in CONDITIONS) + " |")

    significant = sum(q < ALPHA for q in adjusted.values())
    md += ["", f"## Paired costs (pp)", "",
           f"Exact McNemar p; **bold**: significant after Holm over all {len(adjusted)} tests "
           f"({significant} significant).", "",
           "| Model | " + " | ".join(TEST_TITLES[t] for t in TESTS) + " |", "|---|" + "---:|" * 4]
    for m in models:
        cells = []
        for a, b in TESTS:
            test = analyses[m]["tests"][f"{a}->{b}"]
            value = f"{100 * test['difference']:+.1f}"
            value = f"**{value}**" if adjusted[m, f"{a}->{b}"] < ALPHA else value
            cells.append(f"{value} (p={fmt_p(test['p'])}, Holm {fmt_p(adjusted[m, f'{a}->{b}'])})")
        md.append(f"| {title(m)} | " + " | ".join(cells) + " |")

    md += ["", "## Lost responses (of 1,200)", "",
           "Invalid: no answer extracted. Cut off: ended at 16,384 output tokens (in parentheses: still scored "
           "correct; a range where a recorded cut-off matches several responses). Filtered: ended by the "
           "provider's content filter. Empty: no visible text (overlaps the previous columns). Error: ended "
           "by a provider error.", "",
           "| Model | Invalid | Cut off (correct) | Filtered | Empty | Error |", "|---|---:|---:|---:|---:|---:|"]
    for m in models:
        a, lost = analyses[m], analyses[m]["lost"]
        low, high = lost["cut_off_correct"]
        md.append(f"| {title(m)} | {a['invalid']} | {lost['cut_off']} ({low if low == high else f'{low}–{high}'}) | "
                  f"{lost['filtered']} | {lost['empty']} | {lost['error']} |")

    md += ["", "## Costs without lost responses", "",
           "Problems where neither paired response was cut off, filtered or empty; models that lost responses.", "",
           "| Model | Condition | All 300: cost (p) | Kept | Kept: cost (p) |", "|---|---|---:|---:|---:|"]
    for m in models:
        for c in MAPPED:
            full, kept = analyses[m]["tests"][f"regular->{c}"], analyses[m]["without_lost"][c]
            if kept["n"] < full["n"]:
                md.append(f"| {title(m)} | {CONDITION_TITLES[c]} | {100 * full['difference']:+.1f} ({fmt_p(full['p'])}) | "
                          f"{kept['n']} | {100 * kept['difference']:+.1f} ({fmt_p(kept['p'])}) |")

    for field, levels, name in (("digit_count", LENGTHS, "operand length"), ("operation", OPERATIONS, "operation"),
                                ("base", BASES, "base")):
        md += ["", f"## By {name}", "", "Regular accuracy (%), then the operator and digit costs (pp).", "",
               "| Model | " + " | ".join(f"Regular {v}" for v in levels) + " | "
               + " | ".join(f"Operator {v}" for v in levels) + " | " + " | ".join(f"Digit {v}" for v in levels) + " |",
               "|---|" + "---:|" * 3 * len(levels)]
        for m in models:
            regular = [f"{100 * analyses[m][f'by_{field}'][str(v)]['regular']['accuracy']:.0f}" for v in levels]
            costs = [f"{100 * analyses[m][f'cost_by_{field}'][str(v)][c]['difference']:+.0f}"
                     for c in ("operator", "digit") for v in levels]
            md.append(f"| {title(m)} | " + " | ".join(regular + costs) + " |")

    md += ["", "## Operator remapping vs. both", "",
           "Same operator mapping in both conditions; both also remaps the digits.", "",
           "| Model | Operator | Both | Both − operator (pp) | p |", "|---|---:|---:|---:|---:|"]
    for m in models:
        t = analyses[m]["operator_vs_both"]
        md.append(f"| {title(m)} | {t['a_correct']}/300 | {t['b_correct']}/300 | {100 * t['difference']:+.1f} | "
                  f"{fmt_p(t['p'])} |")
    return "\n".join(md) + "\n"


def write_csv(analyses: dict, adjusted: dict) -> None:
    path = OUT / "accuracy.csv"
    with path.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["model", "release_date", "condition", "correct", "n", "accuracy", "wilson_low",
                         "wilson_high", "cost_vs_regular", "mcnemar_p", "holm_p"])
        for m in sorted(analyses, key=lambda m: (release(m), m)):
            for c in CONDITIONS:
                cell = analyses[m]["by_condition"][c]
                test = analyses[m]["tests"].get(f"regular->{c}")
                writer.writerow([m, MODELS[m][4], c, cell["correct"], cell["n"], f"{cell['accuracy']:.6f}",
                                 f"{cell['wilson_95'][0]:.6f}", f"{cell['wilson_95'][1]:.6f}",
                                 f"{test['difference']:.6f}" if test else "", f"{test['p']:.6g}" if test else "",
                                 f"{adjusted[m, f'regular->{c}']:.6g}" if test else ""])
    print(path)


# --- figures ---------------------------------------------------------------------------------

def _two_lines(name: str) -> str:
    if len(name) <= 8:
        return name
    if " " in name:
        return name.replace(" ", "\n", 1)
    head, sep, tail = name.rpartition("-")
    return f"{head}{sep}\n{tail}" if sep else name


def plot_by_condition(analyses: dict) -> None:
    plt = pyplot()
    models = order(analyses)
    per_row = (len(models) + 1) // 2
    figure, axes = plt.subplots(2, 1, figsize=(6.3, 5.0), sharey=True)
    width = 0.2
    for axis, row in zip(axes, (models[:per_row], models[per_row:])):
        for i, m in enumerate(row):
            for k, c in enumerate(CONDITIONS):
                bar(axis, i + (k - 1.5) * width, analyses[m]["by_condition"][c], c, width * 0.92)
        axis.set_xticks(range(len(row)), [_two_lines(title(m)) for m in row], color=INK)
        axis.set_xlim(-0.6, per_row - 0.4)
        axis.set_ylabel("Exact match (%)", color=MUTED, fontsize=8.5)
        style(axis)
    figure.tight_layout(rect=(0, 0, 1, 0.95), h_pad=1.2)
    condition_legend(figure, 1.0)
    save(figure, FIGURES / "main-by-condition.pdf")


LOSS_RAMP = ("#fbfaf8", "#fde3d4", "#fbc3a5", "#f59a72", "#eb6834", "#c94f20", "#9c3a15", "#6b270c")
BASE_RAMP = ("#f4f8fd", "#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b")


def plot_breakdown(analyses: dict) -> None:
    """Accuracy in the mapped condition minus regular accuracy, per base, operation and length."""
    plt = pyplot()
    from matplotlib.colors import LinearSegmentedColormap

    factors = (("base", [str(b) for b in BASES], [str(b) for b in BASES], "Base"),
               ("operation", list(OPERATIONS), ["$+$", "$-$", r"$\times$", r"$\div$"], "Operation"),
               ("digit_count", ["2", "3", "4"], ["2", "3", "4"], "Length"))
    columns = [(field, level, label) for field, levels, labels, _ in factors for level, label in zip(levels, labels)]
    cmap = LinearSegmentedColormap.from_list("loss", LOSS_RAMP)
    models = order(analyses)
    sizes = [len(levels) for _, levels, _, _ in factors]
    positions, x = [], 0
    for size in sizes:
        positions += [x + k for k in range(size)]
        x += size + 0.6
    figure, axes = plt.subplots(1, 2, figsize=(6.3, 1.1 + 0.25 * len(models)), sharey=True)
    for axis, condition in zip(axes, ("operator", "digit")):
        for r, m in enumerate(models):
            for pos, (field, level, _) in zip(positions, columns):
                cells = analyses[m][f"by_{field}"][level]
                value = 100 * (cells[condition]["accuracy"] - cells["regular"]["accuracy"])
                loss = min(max(-value, 0.0), 100.0) / 100
                axis.add_patch(plt.Rectangle((pos - 0.47, r - 0.45), 0.94, 0.9, color=cmap(loss), linewidth=0))
                text = f"{round(value):+d}".replace("-", "−") if round(value) else "0"
                axis.text(pos, r, text, ha="center", va="center", fontsize=5.6, color="white" if loss >= 0.45 else INK)
        axis.set_xlim(-0.6, x - 1.0)
        axis.set_ylim(len(models) - 0.5, -0.5)
        axis.set_xticks(positions, [label for _, _, label in columns], fontsize=6.5, color=MUTED)
        axis.xaxis.tick_top()
        axis.tick_params(length=0)
        start = 0
        for size, (_, _, _, name) in zip(sizes, factors):
            axis.text((positions[start] + positions[start + size - 1]) / 2, -1.75, name, ha="center", va="bottom",
                      fontsize=7, color=INK)
            start += size
        axis.set_xlabel(CONDITION_TITLES[condition], fontsize=8, color=INK)
        for spine in axis.spines.values():
            spine.set_visible(False)
    axes[0].set_yticks(range(len(models)), [title(m) for m in models], fontsize=7.5, color=INK)
    axes[0].tick_params(axis="y", length=0)
    figure.tight_layout(w_pad=1.0, rect=(0, 0, 1, 0.97))
    save(figure, FIGURES / "main-breakdown-cost.pdf")


def plot_by_base(analyses: dict) -> None:
    """Correct responses (of 60) per model, condition and base."""
    plt = pyplot()
    from matplotlib.colors import LinearSegmentedColormap

    cmap = LinearSegmentedColormap.from_list("blue", BASE_RAMP)
    models = order(analyses)
    figure, axes = plt.subplots(1, len(CONDITIONS), figsize=(6.3, 0.9 + 0.27 * len(models)), sharey=True)
    for axis, condition in zip(axes, CONDITIONS):
        cells = [[analyses[m]["by_base"][str(b)][condition] for b in BASES] for m in models]
        axis.imshow([[c["accuracy"] for c in row] for row in cells], cmap=cmap, vmin=0, vmax=1, aspect="auto")
        for r, row in enumerate(cells):
            for k, cell in enumerate(row):
                axis.text(k, r, str(cell["correct"]), ha="center", va="center", fontsize=6.5,
                          color="white" if cell["accuracy"] >= 0.55 else INK)
        axis.set_xticks(range(len(BASES)), [str(b) for b in BASES], fontsize=7, color=MUTED)
        axis.xaxis.tick_top()
        axis.tick_params(length=0)
        axis.set_xlabel(CONDITION_TITLES[condition].replace(" and ", " and\n"), fontsize=7.5, color=INK)
        axis.set_xticks([k - 0.5 for k in range(1, len(BASES))], minor=True)
        axis.set_yticks([r - 0.5 for r in range(1, len(models))], minor=True)
        axis.grid(which="minor", color="white", linewidth=1.5)
        axis.tick_params(which="minor", length=0)
        for spine in axis.spines.values():
            spine.set_visible(False)
    axes[0].set_yticks(range(len(models)), [title(m) for m in models], fontsize=7.5, color=INK)
    figure.supxlabel("Base (columns) within each condition; cell = correct of 60", fontsize=7.5, color=MUTED, y=0.0)
    figure.tight_layout(w_pad=0.6)
    save(figure, FIGURES / "main-by-base.pdf")


FAMILIES = {"OpenAI": ("#2a78d6", "o"), "DeepSeek": ("#eb6834", "s"), "Claude": ("#1baf7a", "D")}
SINGLE_MARKERS = {"gemma-3-27b-it": "v", "qwen3.5-9b": "^", "glm-5.2": "P", "minimax-m3": "X",
                  "gemini-4-carbon": "*", "qwen4-max": "h"}


def family(model: str) -> str | None:
    developer = MODELS[model][1]
    return {"OpenAI": "OpenAI", "DeepSeek": "DeepSeek", "Anthropic": "Claude"}.get(developer)


def plot_timeline(analyses: dict) -> None:
    """Accuracy per condition against release date: one line per developer, open markers for the rest."""
    plt = pyplot()
    import matplotlib.dates as mdates
    from matplotlib.lines import Line2D

    def err(cell):
        low, high = cell["wilson_95"]
        return max(0.0, 100 * (cell["accuracy"] - low)), max(0.0, 100 * (high - cell["accuracy"]))

    dated = sorted(analyses, key=lambda m: (release(m), m))
    singles = [m for m in dated if family(m) is None]
    figure, axes = plt.subplots(2, 2, figsize=(6.3, 5.0), sharex=True, sharey=True)
    for axis, condition in zip(axes.flat, CONDITIONS):
        for name, (color, marker) in FAMILIES.items():
            members = [m for m in dated if family(m) == name]
            xs = [mdates.date2num(release(m)) for m in members]
            cells = [analyses[m]["by_condition"][condition] for m in members]
            ys = [100 * c["accuracy"] for c in cells]
            axis.plot(xs, ys, color=color, linewidth=1.6, zorder=3)
            axis.errorbar(xs, ys, yerr=[[err(c)[0] for c in cells], [err(c)[1] for c in cells]], fmt="none",
                          ecolor=color, elinewidth=0.9, capsize=1.8, zorder=3)
            axis.scatter(xs, ys, marker=marker, s=26, color=color, edgecolor="white", linewidth=0.8, zorder=4)
        for m in singles:
            cell = analyses[m]["by_condition"][condition]
            x, y = mdates.date2num(release(m)), 100 * cell["accuracy"]
            axis.errorbar([x], [y], yerr=[[err(cell)[0]], [err(cell)[1]]], fmt="none", ecolor=MUTED, elinewidth=0.8,
                          capsize=1.6, zorder=2)
            axis.scatter([x], [y], marker=SINGLE_MARKERS.get(m, "o"), s=24, color="white", edgecolor=MUTED,
                         linewidth=1.0, zorder=2)
        style(axis)
        axis.set_title(CONDITION_TITLES[condition], fontsize=8.5, color=INK)
        axis.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 7)))
        axis.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%Y"))
        axis.grid(axis="x", color=GRID, linewidth=0.5, zorder=0)
        axis.set_ylim(-4, 104)
    for axis in axes[:, 0]:
        axis.set_ylabel("Exact match (%)", color=MUTED, fontsize=8.5)
    for axis in axes[1]:
        axis.set_xlabel("Release date", color=MUTED, fontsize=8.5)
    first, last = release(dated[0]), max(release(m) for m in dated)
    axes[0][0].set_xlim(mdates.date2num(date(first.year, max(1, first.month - 2), 1)),
                        mdates.date2num(date(last.year, 12, 31)))
    lines = []
    for name, (color, marker) in FAMILIES.items():
        names = [title(m).removeprefix(name + " ") for m in dated if family(m) == name]
        if len(names) > 1 and all(n.startswith("GPT-") for n in names):
            names = names[:1] + [n.removeprefix("GPT-") for n in names[1:]]
        lines.append(Line2D([], [], color=color, marker=marker, markersize=5, markeredgecolor="white", linewidth=1.6,
                            label=name + ": " + " → ".join(names)))
    points = [Line2D([], [], color="none", marker=SINGLE_MARKERS.get(m, "o"), markersize=5, markerfacecolor="white",
                     markeredgecolor=MUTED, label=title(m)) for m in singles]
    figure.tight_layout(rect=(0, 0, 1, 0.86), h_pad=1.0, w_pad=0.8)
    figure.legend(handles=lines, loc="upper left", bbox_to_anchor=(0.01, 1.0), ncol=1, frameon=False, fontsize=7.5,
                  labelcolor=INK, handlelength=2.0)
    figure.legend(handles=points, loc="upper right", bbox_to_anchor=(0.99, 1.0), ncol=2, frameon=False, fontsize=7.5,
                  labelcolor=INK, handlelength=1.0, columnspacing=1.0)
    save(figure, FIGURES / "main-timeline.pdf")


def main() -> None:
    unmatched = json.loads((RUNS / "main" / "unmatched-finish-reasons.json").read_text())
    analyses = {m: analyse(m, unmatched.get(m, [])) for m in MAIN_MODELS}
    adjusted = holm_family(analyses)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "analysis.json").write_text(json.dumps(analyses, indent=1) + "\n")
    write(OUT / "report.md", report(analyses, adjusted))
    write_csv(analyses, adjusted)
    plot_by_condition(analyses)
    plot_breakdown(analyses)
    plot_by_base(analyses)
    plot_timeline(analyses)


if __name__ == "__main__":
    main()
