"""Error analysis (Chapter 6): which wrong reading of the mapping tables explains each wrong answer.

    uv run python -m symarith.analysis.errors

Every wrong answer of the main evaluation is compared with the answers predicted by predefined wrong
procedures:

- Level 1: one wrong procedure for the whole problem (decode x operator x encode, each read correctly,
  not at all or backwards through the table), plus base and sign errors;
- Level 2: per-digit mixtures (each operand digit decoded correctly or backwards), for answers no
  Level 1 procedure explains.

A fake-mapping control repeats the matching with every wrong reading replaced by a random
permutation, so a share of matches is compared with the share expected by chance. Each wrong answer is
also checked for being a near miss (one edit from the correct answer); the two flags give its
category: mapping, overlap (both), slip (near miss only), procedure (base or sign) or unexplained.

Claims (Digit and Both remapping pooled unless stated):
    H1  digits read backwards explain more wrong answers than chance;
    H2  the share of slips falls with the model's accuracy (Spearman, permutation test);
    H3  reading backwards is the largest mapping family;
    H4  under operator remapping, the operator is read backwards more often than chance.

Writes results/errors/report.md, results/errors/model-free.md, results/errors/items.jsonl and the
figure errors-composition.
"""

from __future__ import annotations

import itertools
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

from symarith.analysis.common import INK, MUTED, RESULTS, RUNS, items, pyplot, responses, save, style, title, write
from symarith.notation import DIGITS, to_base

OUT = RESULTS / "errors"
SEED = 20261019
PLACEBO_DRAWS = 20
BOOTSTRAP_REPS = 2000
OPS = "+-*/"
CONDITIONS = ("regular", "operator", "digit", "both")
DIGIT_CONDITIONS = ("digit", "both")
CONDITION_LABELS = {"regular": "Regular", "operator": "Operator", "digit": "Digit", "both": "Both"}
MIN_CELL = 20  # fewer analysable wrong answers: counts only, no shares or tests
INJECTIONS_PER_ITEM = 5
LEVEL2_RULES = ("ok", "backwards")
# Models by overall accuracy. Floor cases: digit-remapped accuracy below 1%, so their digit errors are
# mostly arithmetic failure; they are shown apart and left out of the pooled comparisons.
PANEL = ("gpt-6.1-sol", "gemini-4-carbon", "gpt-5.6-sol", "deepseek-v4-pro", "gpt-5", "gpt-6.2-sol",
         "claude-sonnet-5.5", "glm-5.2", "deepseek-r1-0528", "claude-sonnet-5", "qwen4-max", "minimax-m3",
         "deepseek-v3-0324", "qwen3.5-9b", "gpt-4.1", "gpt-4o", "gemma-3-27b-it")
MODEL_NAMES = [title(m) for m in PANEL]
FLOOR = {title("gpt-4o"), title("gemma-3-27b-it")}
# Too few wrong answers for shares: every answer that is not correct is listed.
LISTED = tuple(title(m) for m in ("gpt-6.1-sol", "gemini-4-carbon", "gpt-5.6-sol", "deepseek-v4-pro", "gpt-5",
                                  "gpt-6.2-sol"))


# ---------------------------------------------------------------------------- digits

def identity(base: int) -> dict[str, str]:
    return {d: d for d in DIGITS[:base]}


def inverse(mapping: dict[str, str]) -> dict[str, str]:
    return {v: k for k, v in mapping.items()}


def permute(s: str, mapping: dict[str, str]) -> str | None:
    """Apply a symbol map to every digit (a leading minus is a sign); None if a symbol is unmapped."""
    sign, body = ("-", s[1:]) if s.startswith("-") else ("", s)
    try:
        return sign + "".join(mapping[c] for c in body)
    except KeyError:
        return None


def to_int(s: str, base: int) -> int | None:
    try:
        return int(s, base)
    except ValueError:
        return None


def compute(op: str, x: str, y: str, base: int, integer_quotient: bool = False) -> str | None:
    """op applied to two numerals of the given base; exact division only, unless integer_quotient
    (an inexact division then gives its integer part)."""
    a, b = to_int(x, base), to_int(y, base)
    if a is None or b is None:
        return None
    if op == "+":
        v = a + b
    elif op == "-":
        v = a - b
    elif op == "*":
        v = a * b
    elif op == "/":
        if b == 0 or (a % b and not integer_quotient):
            return None
        v = a // b
    else:
        return None
    return to_base(v, base)


def random_permutation(rng: random.Random, base: int) -> dict[str, str]:
    symbols = DIGITS[:base]
    return dict(zip(symbols, rng.sample(symbols, base)))


def norm(answer: str) -> str:
    out = answer.strip().upper()
    for a in "−–—":
        out = out.replace(a, "-")
    return re.sub(r"[\s,$]", "", out)


# ---------------------------------------------------------------------------- items

def make_item(row: dict, model: str = "-", **answer) -> dict:
    """One case of the main evaluation. ``f`` maps ordinary to displayed digits (the identity without
    digit remapping), ``g`` ordinary to displayed operators (None without operator remapping)."""
    base, digits = row["base"], row["condition"] in DIGIT_CONDITIONS
    shown_a, shown_op, shown_b = row["expression"].split(" ")
    f = row["digit_mapping"]
    g = row["operator_mapping"] if row["condition"] in ("operator", "both") else None
    a, b = (permute(shown_a, inverse(f)), permute(shown_b, inverse(f))) if digits else (shown_a, shown_b)
    return {"id": row["id"], "model": model, "condition": row["condition"],
            "key": f"{base}-{row['num1']}{row['operation']}{row['num2']}", "base": base, "op": row["operation"],
            "shown_a": shown_a, "shown_op": shown_op, "shown_b": shown_b, "a": a, "b": b, "f": f, "g": g,
            "in_disp": digits, "out_disp": digits, "answer": row["answer"], "predicted": None, "response": None,
            "correct": None, "truncated": False, **answer}


def ordered(rows) -> list[dict]:
    """Conditions in turn, problems in order within each."""
    return sorted(rows, key=lambda r: (CONDITIONS.index(r["condition"]), r["problem_id"]))


def model_free_items() -> list[dict]:
    return [make_item(row) for row in ordered(items("main").values())]


def model_items(model: str) -> list[dict]:
    """The model's responses. Cut off = ended at the token limit or by a content filter; where a
    recorded cut-off matches several responses, the first of them in order counts."""
    unmatched = json.loads((RUNS / "main" / "unmatched-finish-reasons.json").read_text()).get(model, [])
    left = {i: group["records"] for i, group in enumerate(unmatched)}
    out = []
    for r in ordered(responses("main", model)):
        cut = r["finish_reason"] in ("length", "content_filter")
        for i, group in enumerate(unmatched):
            if r["id"] in group["candidates"] and left[i]:
                left[i] -= 1
                cut = True
        out.append(make_item(r, title(model), predicted=r["extracted"], response=r["response"],
                             correct=r["correct"], truncated=cut))
    return out


# ---------------------------------------------------------------------------- hypotheses

def real_rules(item: dict) -> dict:
    """Reading rules per axis; the first entry of each axis is the correct one."""
    base, f, g = item["base"], item["f"], item["g"]
    ident, finv = identity(base), inverse(item["f"])
    mapped = any(k != v for k, v in f.items())
    if item["in_disp"]:
        dec = {"ok": finv, "none": ident, "backwards": f}
    else:
        dec = {"ok": ident, "unneeded": finv} if mapped else {"ok": ident}  # decoding an ordinary input
    if item["out_disp"]:
        enc = {"ok": f, "none": ident, "backwards": finv}
    else:
        enc = {"ok": ident, "unneeded": f} if mapped else {"ok": ident}  # encoding an ordinary answer
    ops = {"ok": item["op"]}
    if g:
        ops |= {"none": item["shown_op"], "backwards": g.get(item["shown_op"], item["shown_op"])}
    digit = ({k: v for k, v in {"ok": finv, "backwards": f, "copy": ident}.items() if k in LEVEL2_RULES}
             if item["in_disp"] else None)
    return {"decode": dec, "operator": ops, "encode": enc, "digit": digit}


def placebo_rules(item: dict, rng: random.Random) -> dict:
    """Same structure as real_rules, every wrong reading rule replaced by a random permutation
    (correct rules unchanged)."""
    real, base = real_rules(item), item["base"]
    sigma = {name: random_permutation(rng, base) for name in ("dec1", "dec2", "enc1", "enc2")}
    swap_dec = {"none": sigma["dec2"], "backwards": sigma["dec1"], "unneeded": sigma["dec1"]}
    swap_enc = {"none": sigma["enc2"], "backwards": sigma["enc1"], "unneeded": sigma["enc1"]}
    out = {"decode": {k: (v if k == "ok" else swap_dec[k]) for k, v in real["decode"].items()},
           "encode": {k: (v if k == "ok" else swap_enc[k]) for k, v in real["encode"].items()},
           "operator": {k: (v if k == "ok" else rng.choice([o for o in OPS if o != item["op"]]))
                        for k, v in real["operator"].items()},
           "digit": None}
    if real["digit"]:
        out["digit"] = {k: v for k, v in {"ok": real["digit"]["ok"], "backwards": sigma["dec1"],
                                           "copy": sigma["dec2"]}.items() if k in real["digit"]}
    return out


def level1(item: dict, rules: dict, integer_quotient: bool = False) -> dict[str, dict]:
    """label -> {pred, a, b, value}: every wrong combination of decode x operator x encode,
    plus single-axis base / sign deviations. Labels name only axes with alternatives.
    integer_quotient: a wrong reading that gives an inexact division yields its integer part."""
    base, out = item["base"], {}
    axes = [ax for ax in ("decode", "operator", "encode") if len(rules[ax]) > 1]
    for d, dm in rules["decode"].items():
        x, y = permute(item["shown_a"], dm), permute(item["shown_b"], dm)
        if x is None or y is None:
            continue
        for o, oc in rules["operator"].items():
            value = compute(oc, x, y, base, integer_quotient)
            if value is None:
                continue
            for e, em in rules["encode"].items():
                names = {"decode": d, "operator": o, "encode": e}
                label = ",".join(f"{ax}={names[ax]}" for ax in axes) or "correct"
                if all(v == "ok" for v in names.values()):
                    label = "correct"
                out[label] = {"pred": permute(value, em), "a": x, "b": y, "value": value, "encode": e}
    correct = out.get("correct")
    if correct is None:
        return out
    a, b, value = correct["a"], correct["b"], correct["value"]
    enc_ok = rules["encode"]["ok"]
    if base != 10:
        dec_value = str(int(value, base))
        out["base=decimal-result"] = {"pred": permute(dec_value, enc_ok), "a": a, "b": b, "value": dec_value, "encode": "ok"}
        if all(c in "0123456789" for c in a + b):
            v = compute(item["op"], a, b, 10)
            if v is not None:
                out["base=decimal-operands"] = {"pred": permute(v, enc_ok), "a": a, "b": b, "value": v, "encode": "ok"}
    if value.startswith("-"):
        out["sign=dropped"] = {"pred": permute(value[1:], enc_ok), "a": a, "b": b, "value": value, "encode": "ok"}
        if item["g"]:
            pred = permute(value, enc_ok)
            out["sign=operator-mapped"] = {"pred": item["g"]["-"] + pred[1:], "a": a, "b": b, "value": value,
                                           "encode": "ok"}
    return out


DIGIT_PRIORITY = ("ok", "backwards", "copy")
INTEGER_QUOTIENT = "backwards,integer-quotient"


def digit_options(shown: str, rules: dict) -> list[dict[str, str]]:
    """Per position of a displayed operand: ordinary digit -> the first digit rule giving it."""
    per_pos = []
    for s in shown:
        opts: dict[str, str] = {}
        for rule in (r_ for r_ in DIGIT_PRIORITY if r_ in rules["digit"]):
            value = rules["digit"][rule].get(s)
            if value is not None and value not in opts:
                opts[value] = rule
        per_pos.append(opts)
    return per_pos


def level2(predicted: str, item: dict, rules: dict) -> list[dict]:
    """Minimal per-digit explanations of `predicted`: each operand digit read by one of the digit
    rules, correct operator and arithmetic, any encode rule. Fewest deviations (non-ok digits +
    non-ok encoding) wins; all minimal explanations are returned."""
    if not rules["digit"]:
        return []
    base, op = item["base"], item["op"]
    opts_a, opts_b = digit_options(item["shown_a"], rules), digit_options(item["shown_b"], rules)
    enumerate_a = eval_size(opts_a) <= eval_size(opts_b)
    found = []
    for enc_name, em in rules["encode"].items():
        r = permute(predicted, inverse(em))
        rv = to_int(r, base) if r else None
        if rv is None:
            continue
        enum_opts, other_opts = (opts_a, opts_b) if enumerate_a else (opts_b, opts_a)
        for combo in itertools.product(*[list(o.items()) for o in enum_opts]):
            digits = "".join(v for v, _ in combo)
            x = int(digits, base)
            other = solve_other(op, x, rv, enumerate_a)
            if other is None or other < 0:
                continue
            other_s = to_base(other, base).rjust(len(other_opts), "0")
            if len(other_s) != len(other_opts) or any(c not in o for c, o in zip(other_s, other_opts)):
                continue
            other_rules = [o[c] for c, o in zip(other_s, other_opts)]
            enum_rules = [rule for _, rule in combo]
            rules_a, rules_b = (enum_rules, other_rules) if enumerate_a else (other_rules, enum_rules)
            a_s, b_s = (digits, other_s) if enumerate_a else (other_s, digits)
            dev = sum(r_ != "ok" for r_ in rules_a + rules_b) + (enc_name != "ok")
            if dev == 0:
                continue
            kinds = sorted({r_ for r_ in rules_a + rules_b if r_ != "ok"})
            comp = "+".join(kinds) if kinds else "digits-ok"
            if enc_name != "ok":
                comp += f",encode={enc_name}"
            found.append({"a": a_s, "b": b_s, "rules_a": rules_a, "rules_b": rules_b, "encode": enc_name,
                          "dev": dev, "composition": comp})
    if not found:
        return []
    best = min(e["dev"] for e in found)
    return [e for e in found if e["dev"] == best]


def level2_integer_quotient(predicted: str, item: dict, rules: dict) -> list[dict]:
    """Minimal digit readings whose division is not exact and
    whose integer quotient, correctly encoded, is `predicted`. A misread operand rarely divides
    exactly, and models then write the integer part, which the exact-division search above cannot
    match."""
    if item["op"] != "/" or not rules["digit"]:
        return []
    base = item["base"]
    decoded = permute(predicted, inverse(rules["encode"]["ok"]))
    target = to_int(decoded, base) if decoded else None
    if target is None or target < 0:
        return []

    def readings(shown: str) -> list[tuple[str, int, list[str]]]:
        combos = itertools.product(*[list(o.items()) for o in digit_options(shown, rules)])
        return [(digits, int(digits, base), [rule for _, rule in combo])
                for combo in combos for digits in ["".join(v for v, _ in combo)]]

    dividends = readings(item["shown_a"])
    found = []
    for b_s, b, rules_b in readings(item["shown_b"]):
        if b == 0:
            continue
        for a_s, a, rules_a in dividends:
            if a % b and a // b == target:
                found.append({"a": a_s, "b": b_s, "rules_a": rules_a, "rules_b": rules_b, "encode": "ok",
                              "dev": sum(r_ != "ok" for r_ in rules_a + rules_b),
                              "composition": INTEGER_QUOTIENT})
    if not found:
        return []
    best = min(e["dev"] for e in found)
    return [e for e in found if e["dev"] == best]


def eval_size(opts: list[dict]) -> int:
    n = 1
    for o in opts:
        n *= len(o)
    return n


def solve_other(op: str, x: int, r: int, x_is_a: bool) -> int | None:
    """The other operand given one operand x and the result r (exact integer solutions only)."""
    if op == "+":
        return r - x
    if op == "-":
        return x - r if x_is_a else r + x
    if op == "*":
        if x == 0 or r % x:
            return None
        return r // x
    if op == "/":
        if x_is_a:
            if r == 0 or x % r:
                return None
            return x // r
        return r * x if x else None
    return None


def classify(predicted: str, item: dict, rules: dict, extras: dict[str, dict] | None = None,
             integer_quotient: bool = False) -> dict:
    """Category of one wrong answer under one rule set (real or placebo). integer_quotient is the
    main stage's division rule: in Level 1, and after the exact Level 2 search."""
    l1 = level1(item, rules, integer_quotient)
    if extras:
        l1 = {**l1, **extras}
    matches = sorted(k for k, v in l1.items() if k != "correct" and v["pred"] is not None and norm(v["pred"]) == predicted)
    # Parsimony: hypotheses that predict the same answer are resolved to the one with fewest
    # wrong steps (e.g. decode=backwards,encode=ok over decode=backwards,encode=backwards when
    # every result symbol sits on a fixed point or 2-cycle, so encoding direction is invisible).
    fewest = [m for m in matches if deviations(m) == min(map(deviations, matches))] if matches else []
    if len(fewest) == 1:
        return {"category": f"L1:{fewest[0]}", "level": "L1", "l1": fewest, "l2": [],
                "also_matches": [m for m in matches if m != fewest[0]]}
    if fewest:
        return {"category": "L1-ambiguous", "level": "L1-ambiguous", "l1": fewest, "l2": [],
                "also_matches": [m for m in matches if m not in fewest]}
    l2 = level2(predicted, item, rules)
    if not l2 and integer_quotient:
        l2 = level2_integer_quotient(predicted, item, rules)
    comps = sorted({e["composition"] for e in l2})
    if len(comps) == 1:
        return {"category": f"L2:{comps[0]}", "level": "L2", "l1": [], "l2": l2}
    if comps:
        return {"category": "L2-ambiguous", "level": "L2-ambiguous", "l1": [], "l2": l2}
    return {"category": "unexplained", "level": "unexplained", "l1": [], "l2": []}


def deviations(label: str) -> int:
    """Number of wrong steps in a Level 1 label ('decode=backwards,encode=ok' -> 1)."""
    return sum(not part.endswith("=ok") for part in label.split(","))


def remainder(predicted: str, answer: str) -> str:
    if len(predicted) != len(answer):
        return "wrong-length"
    if sum(p != a for p, a in zip(predicted, answer)) == 1:
        return "one-symbol-off"
    return "other"


def single_axis_extras(l1: dict) -> dict:
    return {k: v for k, v in l1.items() if k.startswith(("base=", "sign="))}


# ---------------------------------------------------------------------------- near misses

COMPOSITION = ("mapping", "overlap", "slip", "procedure", "unexplained")


def match_kind(result: dict) -> str | None:
    """'mapping' (a digit or operator mapping misapplied), 'procedure' (only base / sign
    hypotheses match) or None (no hypothesis matches). A tie that includes a mapping
    hypothesis counts as mapping."""
    if result["level"] in ("L2", "L2-ambiguous"):
        return "mapping"
    if result["level"] in ("L1", "L1-ambiguous"):
        return "procedure" if all(m.startswith(("base=", "sign=")) for m in result["l1"]) else "mapping"
    return None


def near_miss(predicted: str, answer: str) -> str | None:
    """Edit type when `predicted` is one edit from `answer` (optimal string alignment distance 1;
    the sign is a symbol), else None."""
    if len(predicted) == len(answer):
        diff = [i for i, (p, a) in enumerate(zip(predicted, answer)) if p != a]
        if len(diff) == 1:
            return "substitution"
        if (len(diff) == 2 and diff[1] == diff[0] + 1 and predicted[diff[0]] == answer[diff[1]]
                and predicted[diff[1]] == answer[diff[0]]):
            return "transposition"
        return None
    inserted = len(predicted) > len(answer)
    longer, shorter = (predicted, answer) if inserted else (answer, predicted)
    if len(longer) - len(shorter) == 1 and any(longer[:i] + longer[i + 1:] == shorter for i in range(len(longer))):
        return "insertion" if inserted else "deletion"
    return None


def substitution(predicted: str, item: dict) -> dict:
    """Sub-label of a one-symbol substitution and its chance rates (the share of the b - 1 wrong
    symbols that would get each label): encode-slip = the ordinary digit d encoded backwards
    (f^-1(d)) or left unencoded (d), displayed output only; adjacent value = a symbol whose value
    is d +/- 1 (a carry or borrow error); other substitution otherwise."""
    answer = norm(item["answer"])
    i = next(k for k, (p, a) in enumerate(zip(predicted, answer)) if p != a)
    s, c, base = predicted[i], answer[i], item["base"]
    enc = item["f"] if item["out_disp"] else identity(base)
    dec = inverse(enc)
    out = {"label": "other substitution", "chance": {"encode-slip": 0.0, "adjacent value": 0.0}}
    if c not in dec:  # the sign
        return out
    d = dec[c]
    slips = ({inverse(item["f"]).get(d), d} - {c, None}) if item["out_disp"] else set()
    value = int(d, base)
    adjacent = {enc[DIGITS[v]] for v in (value - 1, value + 1) if 0 <= v < base} - {c} - slips
    out["chance"] = {"encode-slip": len(slips) / (base - 1), "adjacent value": len(adjacent) / (base - 1)}
    if s in slips:
        out["label"] = "encode-slip"
    elif s in adjacent:
        out["label"] = "adjacent value"
    return out


def compose(result: dict, predicted: str, item: dict) -> dict:
    """Composition category of one wrong answer from its mapping flag and near-miss flag
    with a detail label."""
    answer = norm(item["answer"])
    kind, edit = match_kind(result), near_miss(predicted, answer)
    out = {"composition": None, "detail": None, "edit": edit}
    if edit == "substitution":
        sub = substitution(predicted, item)
        out |= {"substitution": sub["label"], "substitution_chance": sub["chance"]}
    if kind == "procedure":
        out |= {"composition": "procedure", "detail": ",".join(result["l1"])}
    elif kind == "mapping":
        out |= {"composition": "overlap" if edit else "mapping",
                "detail": ("backwards (any)" if BACKWARDS_ANY in family(result["category"])
                           else "operator backwards" if "operator=backwards" in result["category"]
                           else "other mapping")}
    elif edit:
        out |= {"composition": "slip", "detail": out.get("substitution", edit)}
    else:
        out |= {"composition": "unexplained", "detail": remainder(predicted, answer)}
    return out


# ---------------------------------------------------------------------------- working trace


# ---------------------------------------------------------------------------- analysis

BOX_RE = re.compile(r"\\boxed\{((?:[^{}]|\{[^{}]*\})*)\}")


def box_value(box: str) -> str:
    return norm(re.sub(r"\\(?:text|mathrm|mathbf|texttt)\{([^{}]*)\}", r"\1", box))


def answer_status(item: dict, predicted: str) -> str | None:
    """Why a scored-wrong answer is not matched against hypotheses (None = it is matched):
    truncated = cut off (at the token limit or by a content filter) or ending in an unclosed box,
    unless the scored value is the last complete box, which is a committed answer; format = the
    final closed box holds the correct answer but extraction took something else (e.g. the sign of
    -\\text{HFY} is lost); unboxed = the scored value is not the content of any closed box (a
    trailing token taken from unfinished or looping text)."""
    response = item["response"] or ""
    last_open = response.rfind("\\boxed{")
    closed = [box_value(b) for b in BOX_RE.findall(response)]
    if closed and closed[-1] == predicted:
        return None
    if item["truncated"] or (last_open >= 0 and not BOX_RE.match(response, last_open)):
        return "truncated"
    boxes = [box_value(b) for b in BOX_RE.findall(response)]
    if boxes and boxes[-1] == norm(item["answer"]):
        return "format"
    if predicted not in boxes:
        return "unboxed"
    return None


def analyse_item(item: dict, rng: random.Random, draws: int = PLACEBO_DRAWS) -> dict:
    """One scored case: its outcome and, for an analysable wrong answer, its real and placebo
    categories and its composition category."""
    predicted = norm(item["predicted"] or "")
    base_row = {k: item[k] for k in ("id", "model", "condition", "key", "base", "op", "shown_a", "shown_op",
                                     "shown_b", "a", "b", "answer")}
    base_row["predicted"] = predicted
    if item["correct"]:
        return {**base_row, "outcome": "correct"}
    if not (item["response"] or "").strip() or predicted in ("", "[INVALID]"):
        return {**base_row, "outcome": "invalid", "empty": not (item["response"] or "").strip()}
    if predicted == norm(item["answer"]):
        return {**base_row, "outcome": "format"}
    status = answer_status(item, predicted)
    if status:
        return {**base_row, "outcome": status}
    rules = real_rules(item)
    l1 = level1(item, rules, integer_quotient=True)
    extras = single_axis_extras(l1)
    real = classify(predicted, item, rules, integer_quotient=True)
    real["l1_detail"] = {k: l1[k] for k in real["l1"]}
    placebo = Counter()
    placebo_levels = Counter()
    placebo_kinds = Counter()
    for _ in range(draws):
        p = classify(predicted, item, placebo_rules(item, rng), extras=extras, integer_quotient=True)
        placebo[p["category"]] += 1
        placebo_levels[p["level"]] += 1
        placebo_kinds[match_kind(p) or "none"] += 1
    row = {**base_row, "outcome": "wrong", "category": real["category"], "level": real["level"],
           "l1": real["l1"], "also_matches": real.get("also_matches", []), "l2": [{k: e[k] for k in ("a", "b", "rules_a", "rules_b", "encode", "composition")}
                                    for e in real["l2"]],
           "placebo": {k: v / draws for k, v in placebo.items()},
           "placebo_levels": {k: v / draws for k, v in placebo_levels.items()},
           "remainder": remainder(predicted, norm(item["answer"])) if real["level"] == "unexplained" else None,
           "placebo_kinds": {k: v / draws for k, v in placebo_kinds.items()}}
    return {**row, **compose(real, predicted, item)}


def cluster_bootstrap(values: list[float], clusters: list[str], rng: random.Random,
                      reps: int = BOOTSTRAP_REPS) -> tuple[float, float]:
    groups = defaultdict(list)
    for v, c in zip(values, clusters):
        groups[c].append(v)
    keys = list(groups)
    if not keys:
        return 0.0, 0.0
    stats = []
    for _ in range(reps):
        sample = [rng.choice(keys) for _ in keys]
        total = sum(sum(groups[k]) for k in sample)
        count = sum(len(groups[k]) for k in sample)
        stats.append(total / count if count else 0.0)
    stats.sort()
    return stats[int(0.025 * reps)], stats[int(0.975 * reps) - 1]


# Digits read backwards: Level 1 decode=backwards = every operand digit, Level 2 = some digits.
BACKWARDS_ANY = "backwards reading (any)"
BACKWARDS_ALL = "backwards reading: all digits"
BACKWARDS_SOME = "backwards reading: some digits"


def family(category: str) -> list[str]:
    """Aggregate families a category belongs to (for excess tables)."""
    fams = []
    if category.startswith("L1:"):
        fams.append("L1 (any single)")
    if category.startswith("L2:"):
        fams.append("L2 (any single)")
    if category.startswith(("L1:", "L2:")) or category in ("L1-ambiguous", "L2-ambiguous"):
        fams.append("explained (any)")
    if category.startswith("L1:decode=backwards"):
        fams += [BACKWARDS_ANY, BACKWARDS_ALL]
    elif category.startswith("L2:") and "backwards" in category:
        fams += [BACKWARDS_ANY, BACKWARDS_SOME]
    return fams


def collision_table(items: list[dict], integer_quotient: bool = False) -> list[dict]:
    """Model-free identifiability of each Level 1 hypothesis per condition."""
    groups = defaultdict(lambda: defaultdict(Counter))
    n_items = Counter()
    seen = set()
    for item in items:
        uid = (item["condition"], item["key"])
        if uid in seen:
            continue
        seen.add(uid)
        group = item["condition"]
        n_items[group] += 1
        l1 = level1(item, real_rules(item), integer_quotient)
        correct = l1["correct"]["pred"]
        preds = Counter(v["pred"] for k, v in l1.items() if k != "correct" and v["pred"] is not None)
        for label, v in l1.items():
            if label == "correct":
                continue
            c = groups[group][label]
            c["applicable"] += v["pred"] is not None
            if v["pred"] is None:
                continue
            c["equals_correct"] += v["pred"] == correct
            c["identifiable"] += v["pred"] != correct
            c["unique"] += v["pred"] != correct and preds[v["pred"]] == 1
    out = []
    for group, labels in sorted(groups.items(), key=lambda kv: CONDITIONS.index(kv[0])):
        for label, c in sorted(labels.items()):
            out.append({"condition": group, "label": label, "n_items": n_items[group], **c})
    return out


SLIP_KINDS = ("substitution", "transposition", "insertion", "deletion")


def inject_slip(value: str, kind: str, base: int, rng: random.Random) -> str | None:
    """The ordinary-notation result with one slip of the given kind (no new leading zero);
    None if the result admits none (e.g. no two adjacent differing digits to swap)."""
    sign, body = ("-", value[1:]) if value.startswith("-") else ("", value)
    symbols = DIGITS[:base]
    if kind == "substitution":
        pos = rng.randrange(len(body))
        choices = [c for c in symbols if c != body[pos] and not (pos == 0 and c == "0" and len(body) > 1)]
        new = body[:pos] + rng.choice(choices) + body[pos + 1:]
    elif kind == "transposition":
        pairs = [i for i in range(len(body) - 1) if body[i] != body[i + 1] and not (i == 0 and body[1] == "0")]
        if not pairs:
            return None
        i = rng.choice(pairs)
        new = body[:i] + body[i + 1] + body[i] + body[i + 2:]
    elif kind == "insertion":
        pos = rng.randrange(len(body) + 1)
        new = body[:pos] + rng.choice([c for c in symbols if not (pos == 0 and c == "0")]) + body[pos:]
    else:
        if len(body) < 2:
            return None
        pos = rng.randrange(len(body))
        new = body[:pos] + body[pos + 1:]
        if len(new) > 1 and new[0] == "0":
            return None
    return sign + new


def inject_backwards(item: dict, rng: random.Random) -> str | None:
    """Displayed answer when one operand digit (among those whose two readings differ) is decoded
    with f instead of f^-1 and everything else is correct, an inexact division giving its integer
    part; None if no digit qualifies or the divisor is zero."""
    f, finv = item["f"], inverse(item["f"])
    positions = [(side, i) for side in ("shown_a", "shown_b") for i, s in enumerate(item[side]) if f.get(s) != finv.get(s)]
    if not positions:
        return None
    side, i = rng.choice(positions)
    operands = {side_: permute(item[side_], finv) for side_ in ("shown_a", "shown_b")}
    operands[side] = operands[side][:i] + f[item[side][i]] + operands[side][i + 1:]
    value = compute(item["op"], operands["shown_a"], operands["shown_b"], item["base"])
    if value is None and item["op"] == "/":
        divisor = to_int(operands["shown_b"], item["base"])
        if divisor:
            value = to_base(to_int(operands["shown_a"], item["base"]) // divisor, item["base"])
    return None if value is None else norm(permute(value, f))


def injection_tables(items: list[dict], rng: random.Random) -> dict:
    """Model-free checks of the composition step on the main-evaluation problems:
    - slips: INJECTIONS_PER_ITEM slips of each kind per item, correctly encoded -- the share that
      a mapping hypothesis claims (mapping / overlap) instead of slip; substitution sub-label
      shares are their chance rates;
    - backwards: one operand digit decoded backwards, the rest correct (digit-remapped items) --
      the share that looks like a near miss (overlap) rather than mapping."""
    slips, backwards, seen = defaultdict(Counter), defaultdict(Counter), set()
    for item in items:
        uid = (item["condition"], item["key"])
        if uid in seen:
            continue
        seen.add(uid)
        rules = real_rules(item)
        value = level1(item, rules)["correct"]["value"]
        for kind in SLIP_KINDS:
            for _ in range(INJECTIONS_PER_ITEM):
                slipped = inject_slip(value, kind, item["base"], rng)
                if slipped is None:
                    continue
                pred = norm(permute(slipped, rules["encode"]["ok"]))
                comp = compose(classify(pred, item, rules, integer_quotient=True), pred, item)
                for key in ((item["condition"], kind, item["op"]), (item["condition"], kind, "all")):
                    slips[key]["n"] += 1
                    slips[key][comp["composition"]] += 1
                    if comp.get("substitution"):
                        slips[key][f"sub:{comp['substitution']}"] += 1
        if not item["in_disp"]:
            continue
        for _ in range(INJECTIONS_PER_ITEM):
            pred = inject_backwards(item, rng)
            keys = ((item["condition"], item["op"], "all"), (item["condition"], "all", item["base"]))
            if pred is None or pred == norm(item["answer"]):
                for key in keys:
                    backwards[key]["skipped"] += 1
                continue
            comp = compose(classify(pred, item, rules, integer_quotient=True), pred, item)
            for key in keys:
                backwards[key]["n"] += 1
                backwards[key][comp["composition"]] += 1
    return {"slips": [{"condition": c, "kind": k, "op": o, **dict(v)} for (c, k, o), v in sorted(slips.items())],
            "backwards": [{"condition": c, "op": o, "base": b, **dict(v)}
                          for (c, o, b), v in sorted(backwards.items(), key=lambda kv: tuple(map(str, kv[0])))]}


def correct_answer_check(items: list[dict]) -> dict:
    """The Level 1 engine's correct prediction vs. the dataset answer, per distinct problem."""
    distinct = {(i["condition"], i["key"]): i for i in items}
    mismatched = [k for k, i in distinct.items() if level1(i, real_rules(i))["correct"]["pred"] != i["answer"]]
    return {"checked": len(distinct), "mismatched": len(mismatched), "examples": mismatched[:5]}


# ---------------------------------------------------------------------------- report


# ---------------------------------------------------------------------------- claims

# Mapping families: membership of a real or placebo category.
H3_FAMILIES = {
    BACKWARDS_ANY: lambda c: BACKWARDS_ANY in family(c),
    "decode=none": lambda c: c.startswith("L1:") and "decode=none" in c,
    "encode=none/backwards": lambda c: c.startswith(("L1:", "L2:")) and ("encode=none" in c or "encode=backwards" in c),
    "operator=none": lambda c: c.startswith("L1:") and "operator=none" in c,
    "operator=backwards": lambda c: c.startswith("L1:") and "operator=backwards" in c,
    "base": lambda c: c.startswith("L1:base="),
}


def family_excess(rows: list[dict], member, rng: random.Random) -> dict:
    """Real vs placebo share of wrong answers whose category satisfies `member`, with a
    problem-cluster bootstrap CI of the excess."""
    real = [float(member(r["category"])) for r in rows]
    plac = [sum(share for cat, share in r["placebo"].items() if member(cat)) for r in rows]
    diffs = [a - b for a, b in zip(real, plac)]
    lo, hi = cluster_bootstrap(diffs, [r["key"] for r in rows], rng)
    n = len(rows)
    return {"n_wrong": n, "real": sum(real) / n if n else None, "placebo": sum(plac) / n if n else None,
            "excess": sum(diffs) / n if n else None, "ci": [lo, hi]}


def share_ci(rows: list[dict], hit, rng: random.Random) -> dict:
    values = [float(hit(r)) for r in rows]
    lo, hi = cluster_bootstrap(values, [r["key"] for r in rows], rng)
    return {"n": len(rows), "share": sum(values) / len(rows) if rows else None, "ci": [lo, hi]}


def ranks(xs: list[float]) -> list[float]:
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    out = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return out


def spearman(x: list[float], y: list[float]) -> float | None:
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sxx, syy = sum((a - mx) ** 2 for a in rx), sum((b - my) ** 2 for b in ry)
    return sxy / (sxx * syy) ** 0.5 if sxx and syy else None


EXACT_PERMUTATION_MAX_N = 9
MC_PERMUTATIONS = 200_000


def spearman_test(x: list[float], y: list[float]) -> dict:
    """Spearman rho with the one-sided permutation p-value P(rho_perm >= rho): exact up to
    EXACT_PERMUTATION_MAX_N models, Monte Carlo (MC_PERMUTATIONS shuffles, seeded) above."""
    rho = spearman(x, y) if len(x) >= 3 else None
    if rho is None:
        return {"rho": None, "p_one_sided": None, "n": len(x)}
    if len(x) <= EXACT_PERMUTATION_MAX_N:
        perms = [spearman(x, list(p)) for p in itertools.permutations(y)]
        p = sum(r is not None and r >= rho - 1e-12 for r in perms) / len(perms)
        return {"rho": rho, "p_one_sided": p, "n": len(x)}
    rng, shuffled, hits = random.Random(SEED + 11), list(y), 0
    for _ in range(MC_PERMUTATIONS):
        rng.shuffle(shuffled)
        r = spearman(x, shuffled)
        hits += r is not None and r >= rho - 1e-12
    return {"rho": rho, "p_one_sided": (hits + 1) / (MC_PERMUTATIONS + 1), "n": len(x),
            "permutations": MC_PERMUTATIONS}


def condition_groups(row: dict) -> list[str]:
    return [row["condition"], "digit-remapped" if row["condition"] in DIGIT_CONDITIONS else "no digit remapping"]


def composition_table(rows: list[dict], models: list[str] | None = None) -> list[dict]:
    """Per model x condition (and the two pooled groups): outcomes, composition counts, the
    backwards share of mapping + overlap and the placebo-expected mapping share."""
    groups = defaultdict(list)
    for r in rows:
        for g in condition_groups(r):
            groups[(r["model"], g)].append(r)
    out = []
    for (model, group), rs in groups.items():
        wrong = [r for r in rs if r["outcome"] == "wrong"]
        outcomes = Counter(r["outcome"] for r in rs)
        comp = Counter(r["composition"] for r in wrong)
        backwards = Counter(r["composition"] for r in wrong if r["detail"] == "backwards (any)")
        operator_backwards = Counter(r["composition"] for r in wrong if r["detail"] == "operator backwards")
        out.append({"model": model, "condition": group, "n": len(rs), "correct": outcomes["correct"],
                    "excluded": {k: v for k, v in outcomes.items() if k not in ("correct", "wrong")},
                    "n_wrong": len(wrong), **{c: comp[c] for c in COMPOSITION},
                    "mapping_backwards": backwards["mapping"], "overlap_backwards": backwards["overlap"],
                    "backwards_of_mapped": backwards["mapping"] + backwards["overlap"],
                    "mapping_operator_backwards": operator_backwards["mapping"],
                    "operator_backwards_of_mapped": operator_backwards["mapping"] + operator_backwards["overlap"],
                    "placebo_mapping": (sum(r["placebo_kinds"].get("mapping", 0.0) for r in wrong) / len(wrong)
                                        if wrong else None)})
    order = list(CONDITIONS) + ["digit-remapped", "no digit remapping"]
    models = models or MODEL_NAMES
    return sorted(out, key=lambda r: (models.index(r["model"]), order.index(r["condition"])))


def digit_wrong(rows: list[dict], model: str) -> list[dict]:
    return [r for r in rows if r["model"] == model and r["outcome"] == "wrong" and r["condition"] in DIGIT_CONDITIONS]


def h1_h3_tables(rows: list[dict], rng: random.Random, models: list[str] | None = None) -> tuple[list[dict], list[dict]]:
    """H1: backwards (any) excess per model, digit-remapped conditions pooled; H3: excess of each
    mapping family, and whether backwards is the largest for models passing H1."""
    h1, h3 = [], []
    for model in models or MODEL_NAMES:
        wrong = digit_wrong(rows, model)
        tested = len(wrong) >= MIN_CELL
        e = family_excess(wrong, H3_FAMILIES[BACKWARDS_ANY], rng) if wrong else None
        passed = tested and e["ci"][0] > 0
        h1.append({"model": model, "n_wrong": len(wrong), "tested": tested, "excess": e,
                   "pass": passed if tested else None})
        fams = {name: family_excess(wrong, member, rng) for name, member in H3_FAMILIES.items()} if wrong else {}
        largest = max(fams, key=lambda k: fams[k]["excess"]) if fams else None
        h3.append({"model": model, "n_wrong": len(wrong), "families": fams, "largest": largest,
                   "pass": (largest == BACKWARDS_ANY) if passed else None})
    return h1, h3


def h4_table(rows: list[dict], rng: random.Random, models: list[str] | None = None) -> list[dict]:
    """H4: in the Operator condition, is the wrong operator the one a backwards
    reading gives more often than a random wrong operator would be? Also operator=none."""
    out = []
    for model in models or MODEL_NAMES:
        wrong = [r for r in rows if r["model"] == model and r["outcome"] == "wrong" and r["condition"] == "operator"]
        tested = len(wrong) >= MIN_CELL
        fams = {name: family_excess(wrong, H3_FAMILIES[name], rng) for name in ("operator=backwards", "operator=none")} if wrong else {}
        out.append({"model": model, "n_wrong": len(wrong), "tested": tested, "families": fams,
                    "pass": fams["operator=backwards"]["ci"][0] > 0 if tested else None})
    return out


def h2_table(rows: list[dict], rng: random.Random, models: list[str] | None = None) -> dict:
    """Slip share among digit-remapped wrong answers vs. digit-remapped accuracy, per model
    (primary: slip; upper bound: slip + overlap), and Spearman rho over the non-stress-test
    models; also on + and - only."""
    per_model = []
    for model in models or MODEL_NAMES:
        all_rows = [r for r in rows if r["model"] == model and r["condition"] in DIGIT_CONDITIONS]
        wrong = digit_wrong(rows, model)
        addsub = [r for r in wrong if r["op"] in "+-"]
        per_model.append({
            "model": model, "accuracy": sum(r["outcome"] == "correct" for r in all_rows) / len(all_rows),
            "n_wrong": len(wrong), "n_wrong_addsub": len(addsub),
            "primary": share_ci(wrong, lambda r: r["composition"] == "slip", rng),
            "upper": share_ci(wrong, lambda r: r["composition"] in ("slip", "overlap"), rng),
            "primary_addsub": share_ci(addsub, lambda r: r["composition"] == "slip", rng),
            "upper_addsub": share_ci(addsub, lambda r: r["composition"] in ("slip", "overlap"), rng)})
    panel = [m for m in per_model if m["model"] not in FLOOR and m["n_wrong"] >= MIN_CELL]
    tests = {}
    for measure in ("primary", "upper", "primary_addsub", "upper_addsub"):
        usable = [m for m in panel if m[measure]["n"]]
        tests[measure] = spearman_test([m["accuracy"] for m in usable], [m[measure]["share"] for m in usable])
    return {"per_model": per_model, "tests": tests}


def backwards_split(rows: list[dict], rng: random.Random) -> list[dict]:
    """Digit-remapped wrong answers matched by digits read backwards, split into whole-procedure
    decoding (every operand digit backwards, L1) and per-digit mixtures (L2), each against its
    placebo rate. Not one of the claims; describes the H1 matches."""
    whole = lambda c: c.startswith("L1:") and "decode=backwards" in c  # noqa: E731
    mixed = lambda c: c.startswith("L2:") and "backwards" in c  # noqa: E731
    out = []
    for model in MODEL_NAMES:
        wrong = digit_wrong(rows, model)
        out.append({"model": model, "n_wrong": len(wrong),
                    "whole": family_excess(wrong, whole, rng) if wrong else None,
                    "mixed": family_excess(wrong, mixed, rng) if wrong else None})
    return out


def overlap_check(rows: list[dict], rng: random.Random) -> list[dict]:
    """Among digit-remapped near misses that are not procedure errors: share matched by a real
    mapping hypothesis vs. by the placebo rules, per model and pooled over the panel."""
    groups = defaultdict(list)
    for r in rows:
        if (r["outcome"] == "wrong" and r["condition"] in DIGIT_CONDITIONS and r["edit"]
                and r["composition"] != "procedure"):
            groups[r["model"]].append(r)
            if r["model"] not in FLOOR:
                groups["panel (without floor cases)"].append(r)
    out = []
    for model, rs in groups.items():
        real = [float(r["composition"] == "overlap") for r in rs]
        plac = [r["placebo_kinds"].get("mapping", 0.0) for r in rs]
        diffs = [a - b for a, b in zip(real, plac)]
        lo, hi = cluster_bootstrap(diffs, [r["key"] for r in rs], rng)
        out.append({"model": model, "n_near_miss": len(rs), "real": sum(real) / len(rs),
                    "placebo": sum(plac) / len(rs), "excess": sum(diffs) / len(rs), "ci": [lo, hi]})
    return out


def integer_quotient_table(rows: list[dict]) -> list[dict]:
    """Per model, digit-remapped division wrong answers: how many only the integer-quotient rule
    explains, real vs. placebo."""
    category = f"L2:{INTEGER_QUOTIENT}"
    out = []
    for model in MODEL_NAMES:
        wrong = [r for r in digit_wrong(rows, model) if r["op"] == "/"]
        out.append({"model": model, "n_wrong_div": len(wrong), "matched": sum(r["category"] == category for r in wrong),
                    "placebo": (sum(r["placebo"].get(category, 0.0) for r in wrong) / len(wrong)) if wrong else None})
    return out


def near_miss_by_op(rows: list[dict]) -> list[dict]:
    groups = defaultdict(Counter)
    for r in rows:
        if r["outcome"] == "wrong" and r["condition"] in DIGIT_CONDITIONS:
            c = groups[(r["model"], r["op"])]
            c["n"] += 1
            c["near_miss"] += bool(r["edit"])
            c["slip"] += r["composition"] == "slip"
            c["overlap"] += r["composition"] == "overlap"
    models = MODEL_NAMES
    return [{"model": m, "op": o, **dict(c)} for (m, o), c in sorted(groups.items(), key=lambda kv: (models.index(kv[0][0]), OPS.index(kv[0][1])))]


def substitution_table(rows: list[dict]) -> list[dict]:
    """Observed substitution sub-labels among slips vs. their mean chance rate, per condition
    group, pooled over the panel without the floor cases."""
    groups = defaultdict(list)
    for r in rows:
        if r["outcome"] == "wrong" and r.get("substitution") and r["composition"] == "slip" and r["model"] not in FLOOR:
            groups[condition_groups(r)[1]].append(r)
    out = []
    for group, rs in sorted(groups.items()):
        labels = Counter(r["substitution"] for r in rs)
        out.append({"condition": group, "n": len(rs), "observed": {k: labels[k] / len(rs) for k in
                                                                   ("encode-slip", "adjacent value", "other substitution")},
                    "chance": {k: sum(r["substitution_chance"][k] for r in rs) / len(rs) for k in ("encode-slip", "adjacent value")}})
    return out


def pct(x: float | None) -> str:
    return "—" if x is None else f"{100 * x:.1f}%"


def collision_lines(collisions: list[dict]) -> list[str]:
    L = ["## Identifiability of Level 1 hypotheses (model-free)", "",
         "Identifiable = prediction differs from the correct answer; unique = also differs from every other hypothesis.", "",
         "| Cond. | Hypothesis | items | applicable | = correct | identifiable | unique |", "|---|---|---:|---:|---:|---:|---:|"]
    for c in collisions:
        n = c["n_items"]
        L.append(f"| {CONDITION_LABELS[c['condition']]} | {c['label']} | {n} | {c.get('applicable', 0)} | "
                 f"{pct(c.get('equals_correct', 0) / n)} | {pct(c.get('identifiable', 0) / n)} | {pct(c.get('unique', 0) / n)} |")
    return L


def shares(counts: dict, keys: tuple[str, ...]) -> list[str]:
    n = counts.get("n", 0)
    return [pct(counts.get(k, 0) / n) if n else "—" for k in keys]


def write_model_free_report(mf: dict, path: Path) -> None:
    label = lambda c: CONDITION_LABELS.get(c, c)  # noqa: E731
    L = ["# Error analysis: model-free tables", "",
         "Computed from the problems and mappings only: no model answer is read. Seed "
         f"{SEED}; {INJECTIONS_PER_ITEM} injections per item and kind.", "",
         "## Checks", "",
         f"- Level 1 engine's correct prediction vs. the dataset answer: {mf['correct_check']}", "",
         "## Injected slips: how the composition step labels them", "",
         "Each slip is applied to the correct ordinary result, which is then correctly encoded. A true slip should be "
         "labelled *slip*. Injected slips are near misses by construction, so a mapping hypothesis that fits one "
         "turns it into *overlap*: that share is what H2's primary measure (overlap not counted as slip) loses of "
         "true slips.", "",
         "| Cond. | Slip kind | n | mapping | overlap | slip | procedure | unexplained |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    slips = mf["injections"]["slips"]
    for s in (s for s in slips if s["op"] == "all"):
        L.append(f"| {label(s['condition'])} | {s['kind']} | {s['n']} | " + " | ".join(shares(s, COMPOSITION)) + " |")
    L += ["", "Share claimed by a mapping hypothesis (mapping + overlap), per operation:", "",
          "| Cond. | Slip kind | + | − | × | ÷ |", "|---|---|---:|---:|---:|---:|"]
    by_op = {(s["condition"], s["kind"], s["op"]): s for s in slips}
    for s in (s for s in slips if s["op"] == "all"):
        cells = []
        for op in OPS:
            c = by_op.get((s["condition"], s["kind"], op), {})
            cells.append(pct((c.get("mapping", 0) + c.get("overlap", 0)) / c["n"]) if c.get("n") else "—")
        L.append(f"| {label(s['condition'])} | {s['kind']} | " + " | ".join(cells) + " |")
    L += ["", "Substitution sub-labels of injected (uniformly random) substitutions = their chance rates:", "",
          "| Cond. | n | encode-slip | adjacent value | other substitution |", "|---|---:|---:|---:|---:|"]
    for s in (s for s in slips if s["op"] == "all" and s["kind"] == "substitution"):
        L.append(f"| {label(s['condition'])} | {s['n']} | "
                 + " | ".join(shares(s, ("sub:encode-slip", "sub:adjacent value", "sub:other substitution"))) + " |")
    L += ["", "## Injected single-digit backwards decoding", "",
          "One operand digit (among those whose two readings differ) decoded with f instead of f⁻¹, everything else "
          "correct; an inexact division gives its integer part. *overlap* = the true mapping error also looks like a near "
          "miss; skipped = no such digit, or the answer is unchanged.", "",
          "| Cond. | Op | Base | n | skipped | mapping | overlap | slip | procedure | unexplained |",
          "|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for b in mf["injections"]["backwards"]:
        L.append(f"| {label(b['condition'])} | {b['op']} | {b['base']} | {b.get('n', 0)} | {b.get('skipped', 0)} | "
                 + " | ".join(shares(b, COMPOSITION)) + " |")
    L += [""] + collision_lines(mf["collisions"])
    write(path, "\n".join(L) + "\n")


def write_main_report(res: dict, path: Path) -> None:
    label = lambda c: CONDITION_LABELS.get(c, c)  # noqa: E731
    small = lambda n: n < MIN_CELL  # noqa: E731
    L = ["# Error analysis", "",
         "Placebo: "
         f"{PLACEBO_DRAWS} random-permutation draws per wrong answer (seed {SEED}); 95% CIs by problem-cluster "
         f"bootstrap ({BOOTSTRAP_REPS} reps). Cells with fewer than {MIN_CELL} analysable wrong answers show counts only. "
         "Model-free tables: `model-free.md`. Floor cases (digit-remapped accuracy below 1%): "
         + ", ".join(sorted(FLOOR)) + ".", "",
         f"Check: the Level 1 engine's correct prediction vs. the dataset answer: {res['correct_check']}", "",
         "## Composition of wrong answers", "",
         "Analysable wrong = scored wrong and not excluded (invalid / truncated / unboxed / format). Categories: "
         "mapping = a digit or operator mapping hypothesis matches and the answer is not a near miss; "
         "overlap = both; slip = near miss, no hypothesis; procedure = only base / sign hypotheses; unexplained = "
         "neither. Digits b. / operator b. = share of mapping + overlap with digits read backwards / with only the "
         "operator read backwards. Placebo = share of wrong "
         "answers a fake mapping would classify as mapping.", "",
         "| Model | Cond. | n | correct | excluded | wrong | mapping | overlap | slip | procedure | unexplained | digits b. | operator b. | placebo |",
         "|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in res["composition"]:
        n = r["n_wrong"]
        cells = ([str(r[c]) for c in COMPOSITION] if small(n) else [f"{r[c]} ({pct(r[c] / n)})" for c in COMPOSITION])
        mapped = r["mapping"] + r["overlap"]
        back = "—" if small(n) or not mapped else pct(r["backwards_of_mapped"] / mapped)
        op_back = "—" if small(n) or not mapped else pct(r["operator_backwards_of_mapped"] / mapped)
        excl = ", ".join(f"{k} {v}" for k, v in sorted(r["excluded"].items())) or "0"
        L.append(f"| {r['model']} | {label(r['condition'])} | {r['n']} | {r['correct']} | {excl} | {n} | "
                 + " | ".join(cells) + f" | {back} | {op_back} | {'—' if small(n) else pct(r['placebo_mapping'])} |")

    L += ["", "## H1 — backwards reading above chance (Digit + Both pooled)", "",
          "| Model | n wrong | Real | Placebo | Excess [95% CI] | H1 |", "|---|---:|---:|---:|---|---|"]
    for h in res["h1"]:
        e = h["excess"]
        if not h["tested"]:
            L.append(f"| {h['model']} | {h['n_wrong']} | — | — | — | not tested (n < {MIN_CELL}) |")
            continue
        L.append(f"| {h['model']} | {h['n_wrong']} | {pct(e['real'])} | {pct(e['placebo'])} | "
                 f"{pct(e['excess'])} [{pct(e['ci'][0])}, {pct(e['ci'][1])}] | {'holds' if h['pass'] else 'FAILS'} |")

    h2 = res["h2"]
    L += ["", "## H2 — slip share vs. accuracy (Digit + Both)", "",
          "Primary = slip / analysable wrong (overlap not counted); upper = (slip + overlap) / analysable wrong.", "",
          "| Model | accuracy | n wrong | primary [95% CI] | upper [95% CI] | n wrong (+, −) | primary (+, −) | upper (+, −) |",
          "|---|---:|---:|---|---|---:|---:|---:|"]
    fmt = lambda s: "—" if small(s["n"]) else f"{pct(s['share'])} [{pct(s['ci'][0])}, {pct(s['ci'][1])}]"  # noqa: E731
    for m in h2["per_model"]:
        L.append(f"| {m['model']} | {pct(m['accuracy'])} | {m['n_wrong']} | {fmt(m['primary'])} | {fmt(m['upper'])} | "
                 f"{m['n_wrong_addsub']} | {fmt(m['primary_addsub'])} | {fmt(m['upper_addsub'])} |")
    L += ["", f"Spearman ρ (accuracy vs. share) over the models outside the floor cases with at least {MIN_CELL} "
          "wrong answers; one-sided permutation p (exact up to 9 models, Monte Carlo above):", ""]
    for measure, t in h2["tests"].items():
        rho = "—" if t["rho"] is None else f"{t['rho']:.2f}"
        p = "—" if t["p_one_sided"] is None else f"{t['p_one_sided']:.3f}"
        L.append(f"- {measure}: ρ = {rho}, p = {p} (n = {t['n']})")

    L += ["", "## H3 — the largest mapping family (Digit + Both pooled)", "",
          "| Model | n wrong | " + " | ".join(H3_FAMILIES) + " | largest | H3 |", "|---|---:|" + "---|" * len(H3_FAMILIES) + "---|---|"]
    for h in res["h3"]:
        if small(h["n_wrong"]):
            L.append(f"| {h['model']} | {h['n_wrong']} | " + " | ".join("—" for _ in H3_FAMILIES) + " | — | not tested |")
            continue
        cells = [f"{pct(h['families'][k]['excess'])} [{pct(h['families'][k]['ci'][0])}, {pct(h['families'][k]['ci'][1])}]"
                 for k in H3_FAMILIES]
        verdict = {True: "holds", False: "FAILS", None: "— (H1 fails)"}[h["pass"]]
        L.append(f"| {h['model']} | {h['n_wrong']} | " + " | ".join(cells) + f" | {h['largest']} | {verdict} |")

    L += ["", "## H4 — operator read backwards (Operator condition)", "",
          "Placebo: each wrong operator reading replaced by a random wrong operator.", "",
          "| Model | n wrong | operator=backwards: real, placebo, excess [95% CI] | operator=none: real, placebo, excess [95% CI] | H4 |",
          "|---|---:|---|---|---|"]
    for h in res["h4"]:
        if not h["tested"]:
            L.append(f"| {h['model']} | {h['n_wrong']} | — | — | not tested (n < {MIN_CELL}) |")
            continue
        cells = [f"{pct(e['real'])}, {pct(e['placebo'])}, {pct(e['excess'])} [{pct(e['ci'][0])}, {pct(e['ci'][1])}]"
                 for e in (h["families"]["operator=backwards"], h["families"]["operator=none"])]
        L.append(f"| {h['model']} | {h['n_wrong']} | {cells[0]} | {cells[1]} | {'holds' if h['pass'] else 'FAILS'} |")

    L += ["", "## Overlap check: are near misses matched by real mappings more than by fake ones?", "",
          "Digit + Both near misses that are not procedure errors. A clear excess = overlaps are mostly genuine mapping "
          "errors; no excess = mostly slips that a mapping happens to fit.", "",
          "| Model | n near misses | real mapping match | placebo | excess [95% CI] |", "|---|---:|---:|---:|---|"]
    for o in res["overlap"]:
        if small(o["n_near_miss"]):
            L.append(f"| {o['model']} | {o['n_near_miss']} | — | — | — |")
            continue
        L.append(f"| {o['model']} | {o['n_near_miss']} | {pct(o['real'])} | {pct(o['placebo'])} | "
                 f"{pct(o['excess'])} [{pct(o['ci'][0])}, {pct(o['ci'][1])}] |")

    L += ["", "## Near misses by operation (Digit + Both, counts)", "",
          "| Model | Op | n wrong | near miss | slip | overlap |", "|---|---|---:|---:|---:|---:|"]
    for r in res["near_miss_by_op"]:
        L.append(f"| {r['model']} | {r['op']} | {r['n']} | {r.get('near_miss', 0)} | {r.get('slip', 0)} | {r.get('overlap', 0)} |")

    L += ["", "## Integer-quotient rule (Digit + Both, division)", "",
          "Answers only this rule explains: digits read backwards make the division inexact and the model writes "
          "the integer quotient. They count in the backwards family.", "",
          "| Model | n wrong ÷ | matched | placebo |", "|---|---:|---:|---:|"]
    for q in res["integer_quotient"]:
        L.append(f"| {q['model']} | {q['n_wrong_div']} | {q['matched']} | {pct(q['placebo'])} |")

    if res.get("backwards_split"):
        L += ["", "## Digits read backwards: whole numerals vs. per-digit mixtures (Digit + Both)", "",
              "| Model | n wrong | whole: real, placebo, excess [95% CI] | mixed: real, placebo, excess [95% CI] |",
              "|---|---:|---|---|"]
        for r in res["backwards_split"]:
            cells = [f"{pct(e['real'])}, {pct(e['placebo'])}, {100 * e['excess']:.1f} "
                     f"[{100 * e['ci'][0]:.1f}, {100 * e['ci'][1]:.1f}]" if e and r["n_wrong"] >= MIN_CELL else "—"
                     for e in (r["whole"], r["mixed"])]
            L.append(f"| {r['model']} | {r['n_wrong']} | {cells[0]} | {cells[1]} |")
    L += ["", "## Substitution sub-labels among slips vs. chance (without floor cases)", "",
          "| Cond. group | n | encode-slip (chance) | adjacent value (chance) | other |", "|---|---:|---|---|---:|"]
    for s in res["substitutions"]:
        o, c = s["observed"], s["chance"]
        L.append(f"| {s['condition']} | {s['n']} | {pct(o['encode-slip'])} ({pct(c['encode-slip'])}) | "
                 f"{pct(o['adjacent value'])} ({pct(c['adjacent value'])}) | {pct(o['other substitution'])} |")

    L += model_table(res)
    L += ["", "## Every answer that is not correct: " + ", ".join(LISTED), "",
          "| Model | Cond. | Base | Expression | Correct | Answer | Outcome | Category | Detail |", "|---|---|---:|---|---|---|---|---|---|"]
    for r in res["appendix"]:
        L.append(f"| {r['model']} | {label(r['condition'])} | {r['base']} | `{r['shown_a']} {r['shown_op']} {r['shown_b']}` | `{r['answer']}` | "
                 f"`{r['predicted']}` | {r['outcome']} | {r.get('composition') or '—'} | {r.get('detail') or '—'} |")
    write(path, "\n".join(L) + "\n")


def real_chance(e: dict | None) -> str:
    """Real share (chance share) in %, with a dagger when the excess interval includes zero."""
    if not e or e["real"] is None:
        return "–"
    return f"{100 * e['real']:.0f} ({100 * e['placebo']:.0f})" + ("" if e["ci"][0] > 0 else "†")


def model_table(res: dict) -> list[str]:
    """The per-model summary of Chapter 6 and the counts of the models with few wrong answers."""
    h4 = {r["model"]: r for r in res["h4"]}
    h1 = {r["model"]: r for r in res["h1"]}
    h3 = {r["model"]: r for r in res["h3"]}
    h2 = {r["model"]: r for r in res["h2"]["per_model"]}
    split = {r["model"]: r for r in res["backwards_split"]}
    L = ["", "## Summary per model", "",
         "Shares of wrong answers in %, chance share in brackets; † = the excess interval includes zero. Operator: "
         "operator read backwards under operator remapping. Digit and Both pooled: digits read backwards, of them read "
         "digit by digit (of all read backwards), operator read backwards, near misses.", "",
         "| Model | Operator: wrong | Operator read backwards | Digit+Both: wrong | Digits read backwards | "
         "Digit by digit | Operator read backwards | Near misses |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for m in MODEL_NAMES:
        if not (h4[m]["tested"] or h1[m]["tested"]):
            continue
        op = h4[m]["families"].get("operator=backwards") if h4[m]["tested"] else None
        digits = h1[m]["excess"] if h1[m]["tested"] else None
        op_digits = h3[m]["families"].get("operator=backwards") if h1[m]["tested"] else None
        sp = split[m]
        mixed = (f"{round(sp['mixed']['real'] * sp['n_wrong'])} of "
                 f"{round((sp['mixed']['real'] + sp['whole']['real']) * sp['n_wrong'])}" if h1[m]["tested"] else "–")
        near = f"{100 * h2[m]['primary']['share']:.0f}" if h1[m]["tested"] else "–"
        floor = " (floor)" if m in FLOOR else ""
        L.append(f"| {m}{floor} | {h4[m]['n_wrong']} | {real_chance(op)} | {h1[m]['n_wrong']} | {real_chance(digits)} | "
                 f"{mixed} | {real_chance(op_digits)} | {near} |")
    comp = {(r["model"], r["condition"]): r for r in res["composition"]}
    L += ["", "## Models with few wrong answers", "",
          "Wrong answers per condition, then all of them by category: operator read backwards, digits read backwards, "
          "other misreadings, near misses, other.", "",
          "| Model | Regular | Operator | Digit | Both | Operator backwards | Digits backwards | Other misreading | "
          "Near miss | Other |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for m in LISTED:
        cells = [comp[(m, c)] for c in CONDITIONS]
        total = lambda key: sum(c[key] for c in cells)  # noqa: E731
        op_b, dig_b = total("operator_backwards_of_mapped"), total("backwards_of_mapped")
        other = total("mapping") + total("overlap") - op_b - dig_b
        L.append(f"| {m} | " + " | ".join(str(c["n_wrong"]) for c in cells)
                 + f" | {op_b} | {dig_b} | {other} | {total('slip')} | {total('procedure') + total('unexplained')} |")
    return L


PARTS = [("backwards", "#eb6834", "digits read backwards"), ("operator_backwards", "#eda100", "operator read backwards"),
         ("other_mapping", "#f2c9b1", "other misreading"), ("overlap", "#7b5cc4", "misreading and near miss"),
         ("slip", "#2a78d6", "near miss"), ("procedure", "#8f8d87", "base or sign error"),
         ("unexplained", "#d6d4ce", "unexplained")]
FIGURE_CONDITIONS = ("operator", "digit", "both")


def plot_composition(table: list[dict]) -> None:
    """Composition of wrong answers in the three remapped conditions, for the models with at least
    one cell of MIN_CELL wrong answers; floor cases apart."""
    plt = pyplot()
    from matplotlib.patches import Patch

    cells = {(r["model"], r["condition"]): r for r in table}
    shown = [m for m in MODEL_NAMES if any(cells.get((m, c), {}).get("n_wrong", 0) >= MIN_CELL for c in FIGURE_CONDITIONS)]
    panel, floor = [m for m in shown if m not in FLOOR], [m for m in shown if m in FLOOR]
    width = len(FIGURE_CONDITIONS) + 1
    figure, axes = plt.subplots(1, 2, figsize=(6.3, 3.4), sharey=True,
                                gridspec_kw={"width_ratios": [len(panel), max(1, len(floor))]})
    for axis, models in zip(axes, (panel, floor)):
        for m_i, model in enumerate(models):
            for c_i, condition in enumerate(FIGURE_CONDITIONS):
                x = m_i * width + c_i
                r = cells.get((model, condition))
                if not r:
                    continue
                n = r["n_wrong"]
                if n < MIN_CELL:
                    axis.text(x, 2, f"n={n}", rotation=90, ha="center", va="bottom", fontsize=5.5, color=MUTED)
                    continue
                values = {"backwards": r["mapping_backwards"], "operator_backwards": r["mapping_operator_backwards"],
                          "other_mapping": r["mapping"] - r["mapping_backwards"] - r["mapping_operator_backwards"],
                          "overlap": r["overlap"], "slip": r["slip"], "procedure": r["procedure"],
                          "unexplained": r["unexplained"]}
                bottom = 0.0
                for key, color, _ in PARTS:
                    h = 100 * values[key] / n
                    axis.bar(x, h, 0.85, bottom=bottom, color=color, edgecolor="white", linewidth=0.4, zorder=2)
                    bottom += h
                axis.plot([x - 0.42, x + 0.42], [100 * r["placebo_mapping"]] * 2, color=INK, linewidth=0.9, zorder=3)
        style(axis)
        axis.set_xticks([m_i * width + (len(FIGURE_CONDITIONS) - 1) / 2 for m_i in range(len(models))])
        axis.set_xticklabels(models, rotation=35, ha="right", fontsize=7)
    axes[0].set_ylabel("Share of wrong answers (%)", fontsize=8, color=MUTED)
    axes[1].set_title("floor cases", fontsize=7, color=MUTED)
    handles = [Patch(color=color, label=label) for _, color, label in PARTS]
    handles.append(plt.Line2D([], [], color=INK, linewidth=0.9, label="misreadings expected by chance"))
    figure.legend(handles=handles, loc="upper center", ncol=4, fontsize=6.5, frameon=False, bbox_to_anchor=(0.5, 1.08))
    figure.text(0.5, -0.12, "Bars per model, left to right: Operator remapping, Digit remapping, Digit and operator "
                "remapping", ha="center", fontsize=6.5, color=MUTED)
    save(figure, RESULTS / "figures" / "errors-composition.pdf")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    problems = model_free_items()
    model_free = {"correct_check": correct_answer_check(problems),
                  "collisions": collision_table(problems, integer_quotient=True),
                  "injections": injection_tables(problems, random.Random(SEED + 4))}
    write_model_free_report(model_free, OUT / "model-free.md")

    cases = [item for model in PANEL for item in model_items(model)]
    rng = random.Random(SEED)
    rows = [analyse_item(item, rng) for item in cases]
    h1, h3 = h1_h3_tables(rows, random.Random(SEED + 1))
    res = {"correct_check": model_free["correct_check"], "composition": composition_table(rows), "h1": h1,
           "h2": h2_table(rows, random.Random(SEED + 5)), "h3": h3, "h4": h4_table(rows, random.Random(SEED + 7)),
           "overlap": overlap_check(rows, random.Random(SEED + 6)), "near_miss_by_op": near_miss_by_op(rows),
           "integer_quotient": integer_quotient_table(rows), "substitutions": substitution_table(rows),
           "backwards_split": backwards_split(rows, random.Random(SEED + 12)),
           "appendix": [r for r in rows if r["model"] in LISTED and r["outcome"] != "correct"]}
    (OUT / "analysis.json").write_text(json.dumps({k: v for k, v in res.items() if k != "appendix"}, indent=1) + "\n")
    with (OUT / "items.jsonl").open("w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    write_main_report(res, OUT / "report.md")
    plot_composition(res["composition"])


if __name__ == "__main__":
    main()
