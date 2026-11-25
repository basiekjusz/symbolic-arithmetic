"""Loading, scoring, statistics and figure style shared by the analyses."""

from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path

from symarith.extraction import INVALID, extract

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
RUNS = ROOT / "runs"
RESULTS = ROOT / "results"

CONDITIONS = ("regular", "operator", "digit", "both")
CONDITION_TITLES = {"regular": "Regular", "operator": "Operator remapping", "digit": "Digit remapping",
                    "both": "Digit and operator remapping"}

# Display name, developer, weights, reasoning setting of the run, and the official release date of the
# served version with its source. Reasoning: "none" = no reasoning mode, "off"/"on" = set explicitly,
# "default" = the developer's default.
MODELS = {
    "claude-sonnet-5": ("Claude Sonnet 5", "Anthropic", "closed", "default", "2026-06-30",
                        "https://www.anthropic.com/claude/sonnet"),
    "gpt-5.6-sol": ("GPT-5.6", "OpenAI", "closed", "default", "2026-07-09",
                    "https://community.openai.com/t/introducing-gpt-5-6-series-sol-terra-and-luna-coming-july-9-10am-pt/1384931"),
    "deepseek-v4-pro": ("DeepSeek V4 Pro", "DeepSeek", "open", "on", "2026-08-13",
                        "https://www.unite.ai/deepseek-ships-v4-pro-as-its-flagship-model-leaves-preview/"),
    "gemma-3-27b-it": ("Gemma 3 27B IT", "Google", "open", "none", "2025-03-12",
                       "https://blog.google/technology/developers/gemma-3/"),
    "minimax-m3": ("MiniMax M3", "MiniMax", "open", "on", "2026-06-01",
                   "https://www.marktechpost.com/2026/06/01/minimax-releases-minimax-m3-with-msa-architecture-supporting-1m-token-context-native-multimodality-and-agentic-coding/"),
    "glm-5.2": ("GLM 5.2", "Zhipu AI", "open", "on", "2026-06-13", "https://www.eigent.ai/blog/glm-5-2"),
    "qwen3.5-9b": ("Qwen3.5-9B", "Alibaba", "open", "off", "2026-03-02",
                   "https://artificialanalysis.ai/models/qwen3-5-9b"),
    "gpt-4o": ("GPT-4o", "OpenAI", "closed", "none", "2024-05-13", "https://openai.com/index/hello-gpt-4o/"),
    "gpt-6.1-sol": ("GPT-6.1", "OpenAI", "closed", "default", "2026-09-29",
                    "https://techcrunch.com/2026/09/29/openai-launches-gpt-6-1-sol-says-it-nearly-matches-gpt-6-astra-and-costs-less/"),
    "deepseek-v3-0324": ("DeepSeek V3-0324", "DeepSeek", "open", "none", "2025-03-24",
                         "https://api-docs.deepseek.com/news/news250325"),
    "deepseek-r1-0528": ("DeepSeek R1-0528", "DeepSeek", "open", "on", "2025-05-28",
                         "https://api-docs.deepseek.com/news/news250528"),
    "claude-sonnet-5.5": ("Claude Sonnet 5.5", "Anthropic", "closed", "default", "2026-09-28",
                          "https://www.anthropic.com/claude/sonnet"),
    "gpt-6.2-sol": ("GPT-6.2", "OpenAI", "closed", "default", "2026-11-17", "https://llm-stats.com/models/gpt-6.2-sol"),
    "gemini-4-carbon": ("Gemini 4 Carbon", "Google", "closed", "default", "2026-11-10",
                        "https://en.wikipedia.org/wiki/Gemini_(language_model)"),
    "qwen4-max": ("Qwen4 Max", "Alibaba", "closed", "default", "2026-11-16", "https://www.datacamp.com/blog/qwen4-max"),
    "gpt-4.1": ("GPT-4.1", "OpenAI", "closed", "none", "2025-04-14", "https://openai.com/index/gpt-4-1/"),
    "gpt-5": ("GPT-5", "OpenAI", "closed", "default", "2025-08-07", "https://openai.com/index/introducing-gpt-5/"),
}
MAIN_MODELS = tuple(MODELS)


def title(model: str) -> str:
    return MODELS[model][0]


# --- data ------------------------------------------------------------------------------------

def items(experiment: str) -> dict[str, dict]:
    return {row["id"]: row for row in map(json.loads, (DATA / f"{experiment}.jsonl").open())}


def responses(experiment: str, model: str) -> list[dict]:
    """The model's responses joined with their items, with the extracted answer and its score."""
    problems = items(experiment)
    rows = []
    for line in (RUNS / experiment / f"{model}.jsonl").open():
        response = json.loads(line)
        item = problems[response["id"]]
        answer = extract(item, response["response"])
        rows.append({**item, **response, "extracted": answer, "correct": answer == item["answer"],
                     "invalid": answer == INVALID, "empty": not response["response"].strip()})
    return rows


def by_problem(rows: list[dict], field: str = "condition") -> dict[int, dict[str, dict]]:
    out = defaultdict(dict)
    for row in rows:
        out[row["problem_id"]][row[field]] = row
    return out


# --- statistics ------------------------------------------------------------------------------

def wilson(successes: int, total: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if total == 0:
        return 0.0, 0.0
    p = successes / total
    denominator = 1 + z * z / total
    centre = (p + z * z / (2 * total)) / denominator
    margin = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denominator
    return centre - margin, centre + margin


def exact_mcnemar_p(only_a: int, only_b: int) -> float:
    discordant = only_a + only_b
    if discordant == 0:
        return 1.0
    tail = sum(math.comb(discordant, k) for k in range(min(only_a, only_b) + 1)) / 2 ** discordant
    return min(1.0, 2 * tail)


def holm(pvalues: list[float]) -> list[float]:
    """Holm step-down adjusted p-values, in input order."""
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    adjusted, running = [0.0] * len(pvalues), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvalues) - rank) * pvalues[i]))
        adjusted[i] = running
    return adjusted


def accuracy(rows: list[dict]) -> dict:
    k, n = sum(r["correct"] for r in rows), len(rows)
    return {"correct": k, "n": n, "accuracy": k / n if n else 0.0, "wilson_95": list(wilson(k, n))}


def paired(pairs: list[tuple[bool, bool]]) -> dict:
    """Accuracy difference b - a on paired outcomes, with the exact McNemar p."""
    only_a = sum(a and not b for a, b in pairs)
    only_b = sum(b and not a for a, b in pairs)
    n = len(pairs)
    return {"n": n, "a_correct": sum(a for a, _ in pairs), "b_correct": sum(b for _, b in pairs),
            "a_only": only_a, "b_only": only_b, "difference": (only_b - only_a) / n if n else 0.0,
            "p": exact_mcnemar_p(only_a, only_b)}


def fmt_p(p: float) -> str:
    return f"{p:.2g}"


# --- figures ---------------------------------------------------------------------------------

INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
CONDITION_COLORS = {"regular": "#2a78d6", "operator": "#eda100", "digit": "#eb6834", "both": "#1baf7a"}
CONDITION_HATCHES = {"regular": "", "operator": "//", "digit": "..", "both": "xx"}


def pyplot():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    return plt


def save(figure, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, bbox_inches="tight", facecolor="white", metadata={"CreationDate": None})
    pyplot().close(figure)
    print(path)
    return path


def style(axis) -> None:
    axis.set_ylim(0, 105)
    axis.set_yticks([0, 25, 50, 75, 100])
    axis.grid(axis="y", color=GRID, linewidth=0.7, zorder=0)
    axis.set_axisbelow(True)
    for side in ("top", "right"):
        axis.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        axis.spines[side].set_color(MUTED)
    axis.tick_params(colors=MUTED, length=2.5, labelsize=8)


def bar(axis, x, cell: dict, condition: str, width: float) -> None:
    value, (low, high) = cell["accuracy"], cell["wilson_95"]
    axis.bar(x, 100 * value, width, color=CONDITION_COLORS[condition], edgecolor="white",
             hatch=CONDITION_HATCHES[condition], linewidth=0.6, zorder=2)
    axis.errorbar(x, 100 * value, yerr=[[max(0.0, 100 * (value - low))], [max(0.0, 100 * (high - value))]],
                  fmt="none", ecolor=INK, elinewidth=0.8, capsize=1.8, zorder=3)


def condition_legend(figure, anchor_y: float, conditions=CONDITIONS, titles=CONDITION_TITLES) -> None:
    from matplotlib.patches import Patch

    handles = [Patch(facecolor=CONDITION_COLORS[c], edgecolor="white", hatch=CONDITION_HATCHES[c], label=titles[c])
               for c in conditions]
    figure.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, anchor_y), ncol=len(handles),
                  frameon=False, fontsize=8, labelcolor=INK, handlelength=1.6, columnspacing=1.2)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    print(path)
