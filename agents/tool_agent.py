"""
ToolAgent: execution layer that simulates running a plan.

The implementation is deliberately small: it either dispatches to a
named tool (via `utils.tools.run_tool`) when a tool-like instruction is
detected (e.g. arithmetic), or returns a concise simulated execution
summary. This keeps the execution layer testable without requiring real
external infrastructure.
"""

from __future__ import annotations

import re
from typing import Optional

from utils.tools import run_tool


class ToolAgent:
    """Simulate executing a plan string.

    The execution strategy is simple:
    - If a numeric expression is found, dispatch to the calculator tool.
    - Otherwise, return a simulated execution summary string.
    """

    def __init__(self) -> None:
        self.name = "ToolAgent"

    def _extract_expression(self, text: str) -> Optional[str]:
        # very small heuristic to catch simple arithmetic like '2+2' or '123 * 45'
        m = re.search(r"(\d+[\d\s]*[\+\-\*/][\d\s]*\d+)", text)
        if m:
            return m.group(1)
        return None

    def execute(self, plan: str) -> str:
        """Execute `plan` and return a textual result or tool output."""
        if not plan or not plan.strip():
            return "[no plan provided]"

        expr = self._extract_expression(plan)
        if expr:
            try:
                return run_tool("calculator", expr)
            except Exception as exc:  # pragma: no cover - defensive
                return f"[tool error: {exc}]"

        # fallback: produce a short simulated execution response
        # keep this deterministic and small so tests are stable
        summary = plan.strip().splitlines()[0]
        return f"Executed: {summary[:240]}"
