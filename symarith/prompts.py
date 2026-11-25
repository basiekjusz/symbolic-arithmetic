"""Prompt templates.

Every prompt is built from the main-evaluation template. The input/output experiment changes only
the notation sentence, the line label and the final instruction; the flipped-table variant also
mirrors the direction paragraph and the digit table; the answer-only variant changes only the final
instruction.
"""

from __future__ import annotations

from symarith.notation import DIGITS, OPERATIONS, identity, inverse

DIRECTION = (
    "Mapping direction: ORDINARY SYMBOL -> DISPLAYED SYMBOL.\n"
    "The left side is an ordinary digit or operator. The right side is the symbol used in the "
    "expression. To interpret a displayed symbol, find it on the right and read its ordinary "
    "meaning on the left."
)
FLIPPED_DIRECTION = (
    "Mapping direction: DISPLAYED SYMBOL -> ORDINARY SYMBOL.\n"
    "The left side is the symbol used in the expression. The right side is its ordinary digit or "
    "operator. To interpret a displayed symbol, find it on the left and read its ordinary "
    "meaning on the right."
)
NOTATION = (
    "The expression is already written in DISPLAYED notation. Give the result in the same "
    "DISPLAYED notation, encoding every result digit with the digit mapping above."
)
ENDING = "End your response with \\boxed{result}, replacing result with only the encoded numeral."
ORDINARY_ENDING = "End your response with \\boxed{result}, replacing result with only the ordinary numeral."
ANSWER_ONLY_ENDING = (
    "Respond with only \\boxed{result}, replacing result with only the encoded numeral. Do not "
    "write any explanation, decoding steps or intermediate calculations."
)

# Input/output experiment: (notation sentence, line label, final instruction) per task.
IO_TASKS = {
    "B": ("The expression is already written in DISPLAYED notation. Give the result in ORDINARY "
          "notation; do not encode the result digits.", "Expression", ORDINARY_ENDING),
    "C": ("The expression is written in ORDINARY notation; its digits are not encoded. Give the "
          "result in DISPLAYED notation, encoding every result digit with the digit mapping above.",
          "Expression", ENDING),
    "DEC": ("The numeral below is already written in DISPLAYED notation. Rewrite it in ORDINARY "
            "notation by decoding every digit; no arithmetic is needed.", "Numeral", ORDINARY_ENDING),
    "DEC_expr": ("The expression below is already written in DISPLAYED notation. Rewrite the whole "
                 "expression in ORDINARY notation by decoding every digit of both operands. Do not "
                 "evaluate it.", "Expression",
                 "End your response with \\boxed{expression}, replacing expression with only the "
                 "rewritten expression in ORDINARY notation."),
    "ENC": ("The numeral below is written in ORDINARY notation; its digits are not encoded. Rewrite "
            "it in DISPLAYED notation, encoding every digit with the digit mapping above; no "
            "arithmetic is needed.", "Numeral", ENDING),
}


def _table(mapping: dict[str, str], order) -> str:
    return ", ".join(f"{symbol} -> {mapping[symbol]}" for symbol in order)


def arithmetic(base: int, expression: str, digit_mapping: dict[str, str] | None = None,
               operator_mapping: dict[str, str] | None = None, *, notation: str = NOTATION,
               label: str = "Expression", ending: str = ENDING, flipped: bool = False) -> str:
    """The main-evaluation prompt. Without a mapping the table is the identity."""
    digits = DIGITS[:base]
    digit_mapping = digit_mapping or identity(digits)
    operator_mapping = operator_mapping or identity(OPERATIONS)
    direction = DIRECTION
    digit_table = _table(digit_mapping, digits)
    if flipped:
        direction = FLIPPED_DIRECTION
        digit_table = _table(inverse(digit_mapping), digits)
    return (
        f"Work in base-{base}. The notation uses the symbol mappings below.\n\n"
        f"{direction}\n\n"
        f"Digit mapping: {digit_table}\n"
        f"Operator mapping: {_table(operator_mapping, OPERATIONS)}\n\n"
        "The operator mapping applies only to the binary operator between the two operands. A "
        "leading minus sign on a negative result is a sign, not that binary operator: keep the "
        "leading minus sign as '-'.\n\n"
        f"{notation}\n\n"
        f"{label}: {expression}\n\n"
        f"{ending}"
    )


def io_task(task: str, base: int, shown: str, digit_mapping: dict[str, str],
            flipped: bool = False) -> str:
    """Prompt of one input/output task (A, B, C, D, DEC, DEC_expr, ENC). A shows the identity table."""
    if task in ("A", "D"):
        return arithmetic(base, shown, digit_mapping if task == "D" else None, flipped=flipped)
    notation, label, ending = IO_TASKS[task]
    return arithmetic(base, shown, digit_mapping, notation=notation, label=label, ending=ending,
                      flipped=flipped)


def answer_only(base: int, expression: str, digit_mapping: dict[str, str] | None = None) -> str:
    return arithmetic(base, expression, digit_mapping, ending=ANSWER_ONLY_ENDING)
