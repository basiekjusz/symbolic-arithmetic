"""Generate every problem set of the thesis. Deterministic: same seeds, same files.

    main      300 problems x 4 conditions (Chapters 4 and 6)
    io        240 problems at bases 10 and 36 x 7 tasks, and the flipped-table variant (Chapter 5)
    probing   screening set (210 problems) and probing set (1,002 problems), base-10 addition (Chapter 7)
    stress    long addition, 5 operand lengths x 50 pairs (Chapter 8; generated in ``symarith.stress``)

Problems are drawn per base from a pool of 240 (20 per operation x operand-length stratum),
which is put in a fixed stratified order: every consecutive block of 12 problems holds one problem
of each stratum. The main evaluation uses positions 0-59 of every base, the input/output
experiment positions 60-179 of bases 10 and 36.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import random
from pathlib import Path

from symarith import prompts, stress
from symarith.notation import (BASES, DIGITS, OPERATIONS, identity, inverse, is_derangement_without_swaps,
                               misreadings, random_digit_mapping, remap, to_base)

DIGIT_COUNTS = (2, 3, 4)
POOL_SEED = 42
POOL_PER_STRATUM = 20
ORDER_SEED = 20260827
MAIN_SEED = 20261102
MAIN_PER_BASE = 60
IO_SEED = 20261017
IO_BASES = (10, 36)
IO_POSITIONS = range(60, 180)
SCREEN_SEED, SCREEN_PER_LENGTH = 20261005, 70
PROBE_SEED, PROBE_PER_LENGTH = 20261016, 334

CONDITIONS = ("regular", "operator", "digit", "both")
IO_TASKS = ("A", "B", "C", "D", "DEC", "DEC_expr", "ENC")
IO_NOTATION = {"A": ("ordinary", "ordinary"), "B": ("displayed", "ordinary"),
               "C": ("ordinary", "displayed"), "D": ("displayed", "displayed")}
# Operator mappings of the main evaluation: the six 4-cycles, so a table read backwards is
# always distinguishable from the table applied correctly.
FOUR_CYCLES = [
    dict(zip(OPERATIONS, image))
    for image in itertools.permutations(OPERATIONS)
    if all(s != o and image[OPERATIONS.index(s)] != o for o, s in zip(OPERATIONS, image))
]


# --- problem pool ----------------------------------------------------------------------------

def _pool(base: int) -> list[dict]:
    rng = random.Random(POOL_SEED)
    rows = []
    for operation in OPERATIONS:
        for digit_count in DIGIT_COUNTS:
            for _ in range(POOL_PER_STRATUM):
                a, b = (int(rng.choice(DIGITS[1:base])
                            + "".join(rng.choice(DIGITS[:base]) for _ in range(digit_count - 1)), base)
                        for _ in range(2))
                if operation == "/":
                    a = a * b  # exact division: the quotient has digit_count digits
                rows.append({"base": base, "operation": operation, "digit_count": digit_count,
                             "num1": a, "num2": b,
                             "result": a // b if operation == "/" else _apply(operation, a, b)})
    return rows


def _apply(operation: str, a: int, b: int) -> int:
    return {"+": a + b, "-": a - b, "*": a * b}[operation]


def _key(*parts) -> bytes:
    return hashlib.sha256(":".join(str(p) for p in (ORDER_SEED, *parts)).encode()).digest()


def problems(base: int) -> list[dict]:
    """The pool of one base in stratified order."""
    pool = _pool(base)
    strata = {(op, n): [] for op in OPERATIONS for n in DIGIT_COUNTS}
    for index, row in enumerate(pool):
        strata[(row["operation"], row["digit_count"])].append(index)
    for (op, n), indices in strata.items():
        indices.sort(key=lambda i: _key(base, op, n, i))
    order = []
    for block in range(POOL_PER_STRATUM):
        batch = sorted((indices[block] for indices in strata.values()), key=lambda i: _key(base, "batch", block, i))
        order.extend(batch)
    return [pool[i] for i in order]


def _numerals(problem: dict) -> dict:
    base = problem["base"]
    return {"num1_base": to_base(problem["num1"], base), "num2_base": to_base(problem["num2"], base),
            "result_base": to_base(problem["result"], base)}


# --- main evaluation -------------------------------------------------------------------------

def main_set() -> list[dict]:
    rng = random.Random(MAIN_SEED)
    rows = []
    for base in BASES:
        for position, problem in enumerate(problems(base)[:MAIN_PER_BASE]):
            problem = {**problem, **_numerals(problem)}
            while True:
                digit_mapping = random_digit_mapping(rng, base)
                correct, wrong = misreadings(problem, digit_mapping, "displayed", "displayed")
                if correct not in wrong.values():
                    break
            operator_mapping = rng.choice(FOUR_CYCLES)
            problem_id = len(rows) // len(CONDITIONS)
            for condition in CONDITIONS:
                f = digit_mapping if condition in ("digit", "both") else identity(DIGITS[:base])
                g = operator_mapping if condition in ("operator", "both") else identity(OPERATIONS)
                expression = f"{remap(problem['num1_base'], f)} {g[problem['operation']]} {remap(problem['num2_base'], f)}"
                rows.append({
                    "id": f"main-{problem_id:03d}-{condition}", "problem_id": problem_id, "condition": condition,
                    "base": base, "operation": problem["operation"], "digit_count": problem["digit_count"],
                    "num1": problem["num1"], "num2": problem["num2"], "result": problem["result"],
                    "digit_mapping": f, "operator_mapping": g, "expression": expression,
                    "answer": remap(problem["result_base"], f),
                    "prompt": prompts.arithmetic(base, expression, f, g),
                })
    return rows


# --- input/output experiment -----------------------------------------------------------------

def _io_rows(problem: dict, mapping: dict[str, str]) -> list[dict]:
    """Rows of every task for one problem; ``predictions`` are the named misreadings."""
    rows = []
    for task, (input_notation, output_notation) in IO_NOTATION.items():
        correct, predictions = misreadings(problem, mapping, input_notation, output_notation)
        operands = [remap(problem[k], mapping) if input_notation == "displayed" else problem[k]
                    for k in ("num1_base", "num2_base")]
        rows.append({"task": task, "shown": f"{operands[0]} {problem['operation']} {operands[1]}",
                     "input_notation": input_notation, "output_notation": output_notation,
                     "answer": correct, "predictions": predictions})
    shown = [remap(problem[k], mapping) for k in ("num1_base", "num2_base")]
    for operand, numeral in zip(("num1", "num2"), shown):
        rows.append({"task": "DEC", "operand": operand, "shown": numeral, "input_notation": "displayed",
                     "output_notation": "ordinary", "answer": problem[f"{operand}_base"],
                     "predictions": {"copy": numeral, "backwards": remap(numeral, mapping)}})
    op = problem["operation"]
    rows.append({"task": "DEC_expr", "operand": "expression", "shown": f"{shown[0]} {op} {shown[1]}",
                 "input_notation": "displayed", "output_notation": "ordinary",
                 "answer": f"{problem['num1_base']}{op}{problem['num2_base']}",
                 "predictions": {"copy": f"{shown[0]}{op}{shown[1]}",
                                 "backwards": f"{remap(shown[0], mapping)}{op}{remap(shown[1], mapping)}",
                                 "computed": problem["result_base"]}})
    result = problem["result_base"]
    rows.append({"task": "ENC", "operand": "result", "shown": result, "input_notation": "ordinary",
                 "output_notation": "displayed", "answer": remap(result, mapping),
                 "predictions": {"copy": result, "backwards": remap(result, inverse(mapping))}})
    return rows


def _collides(rows: list[dict]) -> bool:
    """A named misreading equals the correct answer (spurious decoding of ordinary input is
    allowed to collide: it was added to the analysis after the mappings were drawn)."""
    return any(value == row["answer"] and not label.startswith("decode=spurious")
               for row in rows for label, value in row["predictions"].items())


def io_set(flipped: bool = False) -> list[dict]:
    """The input/output tasks; ``flipped`` writes every table DISPLAYED -> ORDINARY (no DEC_expr)."""
    rng = random.Random(IO_SEED)
    out = []
    problem_id = 0
    for base in IO_BASES:
        ordered = problems(base)
        for position in IO_POSITIONS:
            problem = {**ordered[position], **_numerals(ordered[position])}
            while True:
                mapping = random_digit_mapping(rng, base)
                rows = _io_rows(problem, mapping)
                if not _collides(rows):
                    break
            for row in sorted(rows, key=lambda r: IO_TASKS.index(r["task"])):
                if flipped and row["task"] == "DEC_expr":
                    continue
                suffix = row["task"] + (f"-{row['operand']}" if row["task"] == "DEC" else "")
                out.append({
                    "id": f"io{'-flipped' if flipped else ''}-{problem_id:03d}-{suffix}",
                    "problem_id": problem_id, "base": base, "operation": problem["operation"],
                    "digit_count": problem["digit_count"], "num1": problem["num1"], "num2": problem["num2"],
                    "result": problem["result"], "reference_subset": position < 120, "digit_mapping": mapping,
                    **{k: v for k, v in row.items()},
                    "prompt": prompts.io_task(row["task"], base, row["shown"], mapping, flipped),
                })
            problem_id += 1
    return out


# --- probing ---------------------------------------------------------------------------------

def _addition_set(seed: int, per_length: int, constrained: bool) -> list[tuple[int, int, dict]]:
    rng = random.Random(seed)
    digits = DIGITS[:10]
    out = []
    for digit_count in DIGIT_COUNTS:
        low, high = 10 ** (digit_count - 1), 10 ** digit_count - 1
        for _ in range(per_length):
            a, b = rng.randint(low, high), rng.randint(low, high)
            while True:
                image = rng.sample(digits, 10)
                mapping = dict(zip(digits, image))
                if is_derangement_without_swaps(mapping) if constrained else image != list(digits):
                    break
            out.append((a, b, mapping))
    return out


def probing_sets() -> dict[str, list[dict]]:
    """``screening``: working vs. answer-only prompts; ``probing``: the transcripts for the probes.
    Every problem appears with regular digits and with its own digit remapping."""
    sets = {}
    for name, seed, per_length, constrained, styles in (
            ("screening", SCREEN_SEED, SCREEN_PER_LENGTH, False, ("working", "answer_only")),
            ("probing", PROBE_SEED, PROBE_PER_LENGTH, True, ("working",))):
        rows = []
        for problem_id, (a, b, mapping) in enumerate(_addition_set(seed, per_length, constrained)):
            for condition, f in (("regular", identity(DIGITS[:10])), ("digit", mapping)):
                expression = f"{remap(str(a), f)} + {remap(str(b), f)}"
                for style in styles:
                    builder = prompts.arithmetic if style == "working" else prompts.answer_only
                    rows.append({
                        "id": f"{name}-{problem_id:04d}-{condition}" + (f"-{style}" if len(styles) > 1 else ""),
                        "problem_id": problem_id, "condition": condition, "style": style,
                        "digit_count": len(str(a)), "num1": a, "num2": b, "result": a + b,
                        "digit_mapping": f, "expression": expression, "answer": remap(str(a + b), f),
                        "prompt": builder(10, expression, f if condition == "digit" else None),
                    })
        sets[name] = rows
    return sets


def all_sets() -> dict[str, list[dict]]:
    return {"main": main_set(), "io": io_set(), "io_flipped": io_set(flipped=True), **probing_sets(),
            "stress": stress.problem_set()}


def write(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in all_sets().items():
        path = out / f"{name}.jsonl"
        path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))
        print(f"{path}: {len(rows)} rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Write every problem set as JSONL.")
    parser.add_argument("--out", type=Path, default=Path("data"))
    write(parser.parse_args().out)
