"""Numerals, symbol mappings and the misreadings of a mapping table."""

from __future__ import annotations

import random

DIGITS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
OPERATIONS = ("+", "-", "*", "/")
BASES = (10, 14, 17, 21, 36)


def to_base(number: int, base: int) -> str:
    if number < 0:
        return "-" + to_base(-number, base)
    out = ""
    while True:
        out = DIGITS[number % base] + out
        number //= base
        if number == 0:
            return out


def remap(numeral: str, mapping: dict[str, str] | None) -> str:
    """Replace every digit through ``mapping``; a leading minus sign is kept."""
    if mapping is None:
        return numeral
    if numeral.startswith("-"):
        return "-" + remap(numeral[1:], mapping)
    return "".join(mapping[d] for d in numeral)


def identity(symbols) -> dict[str, str]:
    return {s: s for s in symbols}


def inverse(mapping: dict[str, str]) -> dict[str, str]:
    return {v: k for k, v in mapping.items()}


def is_derangement_without_swaps(mapping: dict[str, str]) -> bool:
    """No fixed points and no 2-cycles, so the correct, copied and backwards readings of a
    symbol all differ."""
    return all(v != k and mapping[v] != k for k, v in mapping.items())


def random_digit_mapping(rng: random.Random, base: int) -> dict[str, str]:
    symbols = DIGITS[:base]
    while True:
        mapping = dict(zip(symbols, rng.sample(symbols, base)))
        if is_derangement_without_swaps(mapping):
            return mapping


def evaluate(operation: str, a: int, b: int) -> int | None:
    """``a op b``; division is defined only when exact."""
    if operation == "+":
        return a + b
    if operation == "-":
        return a - b
    if operation == "*":
        return a * b
    return a // b if b and a % b == 0 else None


def misreadings(problem: dict, mapping: dict[str, str], input_notation: str,
                output_notation: str) -> tuple[str, dict[str, str]]:
    """The correct answer and the answer of every named misreading of the digit table.

    A displayed input is decoded correctly, not at all, or backwards (through the table as
    written); an ordinary input is read correctly or spuriously decoded. The answer is encoded
    the same way. Divisions that do not come out exact are skipped.
    """
    base, operation = problem["base"], problem["operation"]
    inv = inverse(mapping)
    shown = [remap(problem[k], mapping) if input_notation == "displayed" else problem[k]
             for k in ("num1_base", "num2_base")]
    decoders = ({"ok": inv, "none": None, "backwards": mapping} if input_notation == "displayed"
                else {"ok": None, "spurious": inv})
    encoders = ({"ok": mapping, "none": None, "backwards": inv} if output_notation == "displayed"
                else {"ok": None, "spurious": mapping})
    correct, predictions = None, {}
    for decode, decoder in decoders.items():
        value = evaluate(operation, *(int(remap(s, decoder), base) for s in shown))
        if value is None:
            continue
        ordinary = to_base(value, base)
        for encode, encoder in encoders.items():
            answer = remap(ordinary, encoder)
            if (decode, encode) == ("ok", "ok"):
                correct = answer
            else:
                predictions[f"decode={decode},encode={encode}"] = answer
    return correct, predictions
