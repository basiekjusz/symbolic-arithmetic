"""Stress-test problems: long sums under a digit remapping, each paired with a regular twin.

The regular twin has the same operands, operation, table layout and instructions, with every
digit table replaced by the identity. Every pair is seeded by a hash of its descriptor, so any
pair can be regenerated on its own.

Families (Appendix "Choice of the Task"):
    long_add             the main-evaluation prompt, two operands, one table
    many_addends         ``count`` operands under one table
    double_inverse       input table ORDINARY -> INPUT and output table OUTPUT -> ORDINARY, two
                         different mappings: both conversions need an inverse lookup
    local_mappings       a separate table per operand and for the output
    increment_transcode  double_inverse tables with the second operand fixed to 1
"""

from __future__ import annotations

import hashlib
import json
import random

from symarith import prompts
from symarith.notation import DIGITS, identity, inverse, random_digit_mapping, remap, to_base

VERSION = "stress-v1"
FAMILIES = ("long_add", "many_addends", "double_inverse", "local_mappings", "increment_transcode")
TWO_OPERANDS = ("long_add", "double_inverse", "increment_transcode")
ENDING = "End your response with \\boxed{result}, replacing result with only the encoded numeral."


def _table(mapping: dict[str, str]) -> str:
    return ", ".join(f"{k} -> {mapping[k]}" for k in sorted(mapping))


def _prompt(family: str, base: int, shown: list[str], maps: list[dict], out: dict, count: int) -> str:
    if family in ("long_add", "many_addends"):
        text = prompts.arithmetic(base, " + ".join(shown), maps[0])
        if family == "many_addends":
            text = text.replace("only to the binary operator between the two operands",
                                "to each binary operator between operands")
        return text
    if family in ("double_inverse", "increment_transcode"):
        return (
            f"Work in base-{base}. The notation uses the symbol mappings below.\n\n"
            "Input mapping A direction: ORDINARY SYMBOL -> INPUT SYMBOL.\n"
            "To interpret an input digit, find it on the right and read its ordinary meaning "
            "on the left.\n"
            f"Input mapping A: {_table(maps[0])}\n\n"
            "Output mapping B direction: OUTPUT SYMBOL -> ORDINARY SYMBOL.\n"
            "To encode a result digit, find its ordinary digit on the right and read its "
            "output symbol on the left.\n"
            f"Output mapping B: {_table(inverse(out))}\n\n"
            "The + operator means ordinary addition. The expression is already written in "
            "INPUT notation A. Give the result in OUTPUT notation B, encoding every result "
            "digit using B.\n\n"
            f"Expression: {shown[0]} + {shown[1]}\n\n"
            f"{ENDING}"
        )
    blocks = "\n".join(f"Operand {i + 1} mapping: {_table(m)}\nOperand {i + 1}: {s}"
                       for i, (s, m) in enumerate(zip(shown, maps)))
    return (
        f"Work in base-{base}. The notation uses the symbol mappings below.\n\n"
        "Mapping direction: ORDINARY SYMBOL -> DISPLAYED SYMBOL.\n"
        "The left side is an ordinary digit. The right side is its displayed symbol. "
        "To interpret a displayed symbol, find it on the right and read its ordinary "
        "meaning on the left. Each operand uses only its own labelled mapping. "
        "Operand labels and the number of operands are ordinary decimal metadata.\n\n"
        f"{blocks}\n\nOutput mapping: {_table(out)}\n\n"
        f"Compute the ordinary sum of all {count} operands above. Addition has its "
        "ordinary meaning. Give the result in the DISPLAYED output notation, encoding "
        "every result digit using the Output mapping.\n\n"
        f"{ENDING}"
    )


def pair(family: str, seed: int, index: int, *, base: int = 10, digits: int = 20, count: int = 2) -> list[dict]:
    """One problem as [regular, remapped]."""
    if family not in FAMILIES or (family in TWO_OPERANDS and count != 2) or digits < 1 or count < 2:
        raise ValueError(f"invalid setting: {family}, digits={digits}, count={count}")
    descriptor = {"version": VERSION, "family": family, "seed": seed, "index": index,
                  "parameters": {"base": base, "digits": digits, "count": count}}
    digest = hashlib.sha256(json.dumps(descriptor, sort_keys=True).encode()).hexdigest()
    rng = random.Random(int(digest, 16))
    ordinary = [rng.choice(DIGITS[1:base]) + "".join(rng.choices(DIGITS[:base], k=digits - 1))
                for _ in range(count)]
    if family == "increment_transcode":
        ordinary[1] = "1"
    result = to_base(sum(int(s, base) for s in ordinary), base)
    first = random_digit_mapping(rng, base)
    input_maps = [random_digit_mapping(rng, base) for _ in ordinary] if family == "local_mappings" else [first] * count
    output_map = first
    if family in ("double_inverse", "local_mappings", "increment_transcode"):
        output_map = random_digit_mapping(rng, base)
        while output_map in input_maps:
            output_map = random_digit_mapping(rng, base)
    rows = []
    for condition in ("regular", "remapped"):
        plain = identity(DIGITS[:base])
        maps = input_maps if condition == "remapped" else [plain] * count
        out = output_map if condition == "remapped" else plain
        shown = [remap(s, m) for s, m in zip(ordinary, maps)]
        rows.append({
            **descriptor, "pair_id": digest[:20], "setting": f"{family}-b{base}-d{digits}-k{count}",
            "condition": condition, "operands": ordinary, "result": result, "input_maps": maps,
            "output_map": out, "shown": shown, "symbol_count": sum(map(len, ordinary)) + len(result),
            "prompt": _prompt(family, base, shown, maps, out, count), "answer": remap(result, out),
        })
    return rows


SEED = 2026111950
LENGTHS = (4, 20, 60, 120, 240)
PAIRS_PER_LENGTH = 50


def problem_set() -> list[dict]:
    """The reported stress test: long addition, 50 pairs per operand length."""
    rows = []
    for digits in LENGTHS:
        for index in range(PAIRS_PER_LENGTH):
            for row in pair("long_add", SEED, index, digits=digits):
                rows.append({"id": f"stress-{digits:03d}-{index:02d}-{row['condition']}", "digits": digits,
                             "index": index, **{k: row[k] for k in ("pair_id", "condition", "operands", "result",
                                                                   "input_maps", "output_map", "shown", "prompt",
                                                                   "answer")}})
    return rows
