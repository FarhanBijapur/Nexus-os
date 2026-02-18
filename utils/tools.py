"""
Utility tools that can be invoked by the orchestrator or other agents.

The idea is to keep tools self‑contained and easy to extend; they are
called by name and return a string result. For hackathon purposes we
include a trivial calculator and a stub for any future tool such as a
web search or external API integration.
"""

from __future__ import annotations

import math
from typing import Any


def calculator(expression: str) -> str:
    """Evaluate a basic mathematical expression safely.

    The function only exposes a very limited subset of Python's builtins to
    avoid security problems. It is intended for simple arithmetic like
    ``2+2`` or ``math.sqrt(16)``. Anything more complex will raise an error.
    """
    if not isinstance(expression, str) or not expression.strip():
        return ""  # nothing to compute

    # allowed names (we intentionally avoid __builtins__)
    allowed = {"math": math}
    try:
        result: Any = eval(expression, {"__builtins__": {}}, allowed)
    except Exception as exc:  # pragma: no cover - errors are part of output
        return f"[calculator error: {exc}]"

    return str(result)


def run_tool(name: str, input_text: str) -> str:
    """Dispatch to a named tool.

    Returns a human-readable string (possibly empty) and raises
    :class:`ValueError` for unknown tools. This keeps the orchestrator code
    simple while giving us a place to add more functionality later.
    """
    name = name.lower()
    if name == "calculator":
        return calculator(input_text)
    # future tools can be added here
    raise ValueError(f"Unknown tool: {name}")
