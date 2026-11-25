"""Answer extraction: the final ``\\boxed{}`` numeral of a response.

1. The answer is the numeral at the very end of the response, allowing for closing brackets,
   markdown, subscripts and a trailing "in base-N".
2. If the end of the response holds no numeral, the answer is the last non-empty boxed value that
   is not a placeholder echoed from the prompt (``\\boxed{result}``).
3. A response that repeats its answer can stop inside a box (``\\boxed{D14E34} \\boxed{D``). If
   the unclosed tail is a prefix of the last complete box, that box is the answer.

A response with no answer extracts as ``[invalid]`` and is scored wrong.
"""

from __future__ import annotations

import re

INVALID = "[invalid]"
PLACEHOLDERS = {"result", "answer"}
_END = re.compile("(-?[A-Z0-9]+)[₀-₉]*(_\\{?\\d+\\}?)?( in base-\\d+)?[\\*\\\\n\\s\\]\\$\\}\\.\\)\\`\\'\\\\]*\\Z")
_BOX = re.compile(r"\\boxed\{\s*(-?[A-Za-z0-9]+)")
_CLOSED = re.compile(r"\\boxed\{\s*(-?[A-Za-z0-9]+)\s*\}")
_TAIL = re.compile(r"\\boxed\{\s*(-?[A-Za-z0-9]*)\Z")


def answer(response: str | None) -> str:
    if not isinstance(response, str):
        return INVALID
    match = _END.search(response)
    value = match.group(1).strip() if match else INVALID
    if value == INVALID:
        value = next((c.strip() for c in reversed(_BOX.findall(response))
                      if c.strip() and c.strip().lower() not in PLACEHOLDERS), INVALID)
    tail = _TAIL.search(response)
    if not tail:
        return value
    closed = [c for c in _CLOSED.findall(response) if c.lower() not in PLACEHOLDERS]
    if closed and closed[-1].startswith(tail.group(1)):
        return closed[-1]
    return tail.group(1) or value


_ANY_BOX = re.compile(r"\\boxed\{((?:[^{}]|\{[^{}]*\})*)\}")
_NORMALISE = (
    (r"\\text\{([^{}]*)\}", r"\1"), (r"\\mathrm\{([^{}]*)\}", r"\1"),
    (r"\\times|×|\\cdot|·|∗|\\ast", "*"), (r"\\div|÷", "/"), (r"−|–|—", "-"),
    (r"\\[,;!: ]|\\quad|[\s$]|\\\(|\\\)", ""),
)


def expression(response: str | None) -> str:
    """The last boxed expression, normalised to a compact form such as ``39*51`` (LaTeX
    wrappers, spaces and operator variants removed)."""
    if not isinstance(response, str):
        return INVALID
    for candidate in reversed(_ANY_BOX.findall(response)):
        for pattern, replacement in _NORMALISE:
            candidate = re.sub(pattern, replacement, candidate)
        if candidate and candidate.lower() not in {"expression", "result", "answer"}:
            return candidate
    return INVALID


def extract(item: dict, response: str | None) -> str:
    return expression(response) if item.get("task") == "DEC_expr" else answer(response)
