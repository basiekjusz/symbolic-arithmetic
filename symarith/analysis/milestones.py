"""Milestones (Chapter 9): when a level of robustness was first reached in the panel.

    uv run python -m symarith.analysis.milestones     # after symarith.analysis.main and .stress

Combines the main evaluation (17 models) and the long-addition stress test (five OpenAI models). A level
is dated by the release of the first model in the panel that reaches it: an upper bound on when it was
first reached (the stress test has no model between GPT-4.1, April 2025, and GPT-5.6, July 2026).

* mostly solved: at least half of the problems correct in that condition (or at that length);
* reliable: regular accuracy of at least 95% and, for a remapping, no significant cost (main evaluation:
  Holm over its 68 paired tests; stress test: Holm within each model) at that length and every shorter one;
* at ceiling: at least 99% in each of the four conditions.

Writes results/milestones.md and the figure milestones.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from typing import Mapping, Sequence

from symarith.analysis.common import CONDITION_TITLES, CONDITIONS, INK, MODELS, MUTED, RESULTS, pyplot, save, title, write
from symarith.analysis.main import holm_family
from symarith.analysis.stress import MODELS as STRESS

STRESS_MODELS = {m["label"]: m["name"] for m in STRESS}
RELEASED = {m["label"]: m["released"] for m in STRESS}
STRESS_LENGTHS = (20, 60, 120, 240)
ALPHA = 0.05
MOSTLY, RELIABLE, CEILING = 0.50, 0.95, 0.99
PANEL_END = date(2026, 11, 30)  # a level no model reaches is "not reached by" this month


def release(model: str) -> date:
    return date.fromisoformat(MODELS[model][4])


def by_date(analyses: Mapping) -> list[str]:
    return sorted(analyses, key=lambda m: (release(m), m))


def adjusted(analyses: Mapping) -> dict:
    return holm_family(analyses)


@dataclass(frozen=True)
class Level:
    model: str | None  # display name of the first model that reaches it, None if none does
    released: date | None
    key: str | None = None  # its analysis stem (main evaluation) or stress-test label


@dataclass(frozen=True)
class Row:
    lane: str
    label: str
    kind: str  # "regular", a remapped condition, "ceiling", "conventional-240" or "digits-<n>"
    mostly: Level | None  # None where the row has only one level (ceiling)
    reliable: Level


def _first(candidates: Sequence[tuple[date, str]], ok) -> Level:
    for released, name in candidates:
        if ok(name):
            return Level(name, released, name)
    return Level(None, None)


def benchmark_rows(analyses: Mapping) -> list[Row]:
    order = by_date(analyses)
    holm = adjusted(analyses)

    def acc(m, c):
        return analyses[m]["by_condition"][c]["accuracy"]

    def first(ok):
        for m in order:
            if ok(m):
                return Level(title(m), release(m), m)
        return Level(None, None)

    rows = [Row("benchmark", "Regular", "regular", first(lambda m: acc(m, "regular") >= MOSTLY),
                first(lambda m: acc(m, "regular") >= RELIABLE))]
    for c in CONDITIONS[1:]:
        rows.append(Row(
            "benchmark", CONDITION_TITLES[c], c, first(lambda m, c=c: acc(m, c) >= MOSTLY),
            first(lambda m, c=c: acc(m, "regular") >= RELIABLE and holm[m, f"regular->{c}"] >= ALPHA)))
    rows.append(Row("benchmark", "All four at ceiling", "ceiling", None,
                    first(lambda m: all(acc(m, c) >= CEILING for c in CONDITIONS))))
    return rows


def stress_rows(summary: Mapping) -> list[Row]:
    models = [(date.fromisoformat(RELEASED[k]), k) for k in STRESS_MODELS]
    models.sort()
    points = {k: summary["models"][k]["points"] for k in STRESS_MODELS}

    def arm(k, n, a):
        return points[k][str(n)]["arms"][a]["accuracy"]

    def free(k, n):
        p = points[k][str(n)]
        return (not p["floor"] and arm(k, n, "regular") >= RELIABLE and p["holm_p_model"] is not None
                and p["holm_p_model"] >= ALPHA)

    def level(ok):
        lv = _first(models, ok)
        return Level(STRESS_MODELS[lv.model] if lv.model else None, lv.released, lv.key)

    rows = [Row("stress", "Conventional, 240 digits", "conventional-240", level(lambda k: arm(k, 240, "regular") >= MOSTLY),
                level(lambda k: arm(k, 240, "regular") >= RELIABLE))]
    tested = sorted(int(d) for d in points["gpt-6.1-sol"])
    for n in STRESS_LENGTHS:
        shorter = [d for d in tested if d <= n]
        rows.append(Row("stress", f"Digit remapping, {n} digits", f"digits-{n}",
                        level(lambda k, n=n: arm(k, n, "remapped") >= MOSTLY),
                        level(lambda k, s=tuple(shorter): all(free(k, d) for d in s))))
    return rows


def _cell(level: Level | None) -> str:
    if level is None:
        return "—"
    if level.model is None:
        return f"not reached by {PANEL_END:%b %Y}"
    return f"{level.released:%b %Y} ({level.model})"


def markdown(rows: Sequence[Row]) -> str:
    lines = [
        "# Milestones of remapped-notation robustness",
        "",
        "Each level is dated by the release of the first model in the",
        "panel that reaches it (an upper bound on when it was first reached). Mostly solved: at least 50% correct.",
        "Reliable: conventional at least 95% and, for a remapping, no significant cost after Holm (main",
        "evaluation: 68 paired tests; stress test: per-model family) at that length and every shorter one.",
        "Ceiling: at least 99% in every condition. Stress test: OpenAI models only (GPT-4o, GPT-4.1, GPT-5.6,",
        "GPT-6.1, GPT-6.2), 50 pairs per length.",
        "",
        "| Lane | Row | Mostly solved | Reliable |",
        "|---|---|---|---|",
    ]
    lane_titles = {"benchmark": "Benchmark", "stress": "Long decimal addition"}
    for r in rows:
        lines.append(f"| {lane_titles[r.lane]} | {r.label} | {_cell(r.mostly)} | {_cell(r.reliable)} |")
    return "\n".join(lines) + "\n"


@dataclass
class Event:
    released: date
    title: str  # model name, or a heading for the levels not reached
    lines: list[str]
    reached: bool = True


def events(rows: Sequence[Row], analyses: Mapping, summary: Mapping) -> list[Event]:
    """One event per model that is first to reach some level, with what it reached (numbers from the data).

    "Mostly solved" is left out for a level the same model also reaches reliably, and among the long-addition
    lengths only the longest one a model handles without cost is named. Levels no model reaches form a last,
    open event at the end of the panel."""
    holm = adjusted(analyses)
    points = {k: summary["models"][k]["points"] for k in STRESS_MODELS}

    def pct(m, c):
        return f"{100 * analyses[m]['by_condition'][c]['accuracy']:.0f}%"

    def cost(m, c):
        g = analyses[m]["by_condition"][c]["accuracy"] - analyses[m]["by_condition"]["regular"]["accuracy"]
        return f"{100 * g:.0f}\u2009pp".replace("-", "\u2212")

    def stress_pct(k, n, a):
        return f"{100 * points[k][str(n)]['arms'][a]['accuracy']:.0f}%"

    # Grouped by model name: GPT-6.1 is one model in both experiments (different stems).
    by_name: dict[str, Event] = {}
    found: dict[str, list[tuple[str, str]]] = {}
    keys: dict[str, dict[str, str]] = {}
    for r in rows:
        for which, lv in (("mostly", r.mostly), ("reliable", r.reliable)):
            if lv is None or lv.key is None:
                continue
            if which == "mostly" and r.reliable.key == lv.key:
                continue
            found.setdefault(lv.model, []).append((r.kind, which))
            keys.setdefault(lv.model, {})[r.lane] = lv.key
            by_name.setdefault(lv.model, Event(lv.released, lv.model, []))
    for name, hits in found.items():
        kinds = dict(hits)
        key, skey = keys[name].get("benchmark"), keys[name].get("stress")
        out = by_name[name].lines
        if kinds.get("regular") == "mostly":
            out.append(f"Conventional {pct(key, 'regular')}, remapped digits {pct(key, 'digit')}")
        if kinds.get("regular") == "reliable":
            out.append(f"Conventional reliable ({pct(key, 'regular')})")
        if kinds.get("operator") == "mostly":
            out.append(f"Remapping partly works: operators {pct(key, 'operator')}, "
                       f"digits {pct(key, 'digit')}")
        singles = [c for c in ("operator", "digit") if kinds.get(c) == "reliable"]
        if len(singles) == 2:
            out.append("No cost of either remapping alone")
        for c in singles if len(singles) == 1 else []:
            out.append(f"No cost of {CONDITION_TITLES[c].lower()}")
        if kinds.get("both") == "mostly":
            out.append(f"Both together {cost(key, 'both')}")
        if kinds.get("both") == "reliable":
            if all(holm[key, f"regular->{c}"] >= ALPHA for c in CONDITIONS[1:]):
                out.append("No significant cost of any remapping")
            else:
                out.append("No cost of both remappings together")
        if kinds.get("ceiling") == "reliable":
            out.append("Benchmark at ceiling (\u2265\u200999% in every condition)")
        long = []
        if kinds.get("conventional-240") == "reliable":
            long.append(f"240-digit conventional {stress_pct(skey, 240, 'regular')}")
        free = [int(k.split("-")[1]) for k, w in hits if k.startswith("digits-") and w == "reliable"]
        if free:
            long.append(f"remapped digits free up to {max(free)} digits")
        if long:
            out.append("Long addition: " + ", ".join(long))
    result = sorted((e for e in by_name.values() if e.lines), key=lambda e: e.released)
    missing = [int(r.kind.split("-")[1]) for r in rows if r.kind.startswith("digits-") and r.reliable.key is None]
    if missing:
        ref = "gpt-6.1-sol"
        longest = max(missing)
        result.append(Event(PANEL_END, "Not reached yet", [
            f"Remapped long addition free at {min(missing)}+ digits",
            f"GPT-6.1 at {longest} digits: {stress_pct(ref, longest, 'regular')} conventional, "
            f"{stress_pct(ref, longest, 'remapped')} remapped",
        ], reached=False))
    return result


def plot(evts: Sequence[Event], path):
    """Timeline of blocks: events evenly spaced along a horizontal axis (order, not proportional time),
    each a box joined to its dot by a vertical line, alternately above and below, with the date at the dot."""
    import textwrap

    from matplotlib.patches import FancyBboxPatch
    from matplotlib.transforms import Bbox

    accent, fill = "#2a78d6", "#eaf2fc"
    n = len(evts)
    figure, axis = pyplot().subplots(figsize=(7.0, 3.6))
    axis.set_xlim(0, n)
    axis.set_ylim(-1.0, 1.0)
    axis.axis("off")
    axis.plot([0.15, n - 0.15], [0, 0], color=MUTED, linewidth=1.0, zorder=1)
    placed = []
    for i, e in enumerate(evts):
        x, side = i + 0.5, (1 if i % 2 == 0 else -1)
        stem = 0.2 * side
        axis.plot([x, x], [0, stem], color=accent if e.reached else MUTED, linewidth=1.0, zorder=1,
                  linestyle="-" if e.reached else (0, (2, 2)))
        axis.scatter([x], [0], s=36, facecolor=accent if e.reached else "white", edgecolor=accent, linewidth=1.3,
                     zorder=3)
        when = f"{e.released:%b %Y}" if e.reached else f"by {e.released:%b %Y}"
        axis.annotate(when, (x, 0), xytext=(0, -7 * side), textcoords="offset points", ha="center",
                      va="top" if side == 1 else "bottom", fontsize=7.5, color=MUTED)
        body = "\n".join(textwrap.fill(line, 22) for line in e.lines)
        if side == 1:
            text = axis.annotate(body, (x, stem), xytext=(0, 8), textcoords="offset points", ha="center",
                                 va="bottom", fontsize=7.5, color=INK, linespacing=1.2, zorder=4)
            head = axis.annotate(e.title, xy=(0.5, 1.0), xycoords=text, xytext=(0, 3), textcoords="offset points",
                                 ha="center", va="bottom", fontsize=8, fontweight="bold", color=INK, zorder=4)
        else:
            head = axis.annotate(e.title, (x, stem), xytext=(0, -8), textcoords="offset points", ha="center",
                                 va="top", fontsize=8, fontweight="bold", color=INK, zorder=4)
            text = axis.annotate(body, xy=(0.5, 0.0), xycoords=head, xytext=(0, -3), textcoords="offset points",
                                 ha="center", va="top", fontsize=7.5, color=INK, linespacing=1.2, zorder=4)
        placed.append((e, x, head, text))
    renderer = figure.canvas.get_renderer()
    pad = 5 * figure.dpi / 72
    to_data = axis.transData.inverted()
    boxes = [Bbox.union([h.get_window_extent(renderer), t.get_window_extent(renderer)]) for _, _, h, t in placed]
    half = max(b.width for b in boxes) / 2 + pad  # one width for every block
    for (e, x, head, text), box in zip(placed, boxes):
        cx = box.x0 + box.width / 2
        (bx0, by0), (bx1, by1) = to_data.transform([(cx - half, box.y0 - pad), (cx + half, box.y1 + pad)])
        axis.add_patch(FancyBboxPatch((bx0, by0), bx1 - bx0, by1 - by0, boxstyle="round,pad=0,rounding_size=0.04",
                                      facecolor=fill if e.reached else "white", edgecolor=accent if e.reached
                                      else MUTED, linewidth=0.8, zorder=2, mutation_aspect=0.6,
                                      linestyle="-" if e.reached else (0, (3, 2)), clip_on=False))
    return save(figure, path)


def main() -> None:
    analyses = json.loads((RESULTS / "main" / "analysis.json").read_text())
    summary = json.loads((RESULTS / "stress" / "summary.json").read_text())
    rows = benchmark_rows(analyses) + stress_rows(summary)
    write(RESULTS / "milestones.md", markdown(rows))
    plot(events(rows, analyses, summary), RESULTS / "figures" / "milestones.pdf")


if __name__ == "__main__":
    main()
