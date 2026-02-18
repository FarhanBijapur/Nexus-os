"""
PlannerAgent: creates structured plans for a given task using the shared LLM.

This agent is intentionally small and relies on the existing BaseAgent
abstraction which wraps the centralized `core.llm.generate_response` helper.
"""

from __future__ import annotations

from typing import List

from agents.base_agent import BaseAgent


class PlannerAgent(BaseAgent):
    """Generate a structured execution plan for a task.

    Methods
    -------
    plan(task: str) -> str
        Return a short, structured plan (bullet list or short paragraphs).
    """

    def __init__(self) -> None:
        super().__init__(
            name="PlannerAgent",
            role="Generate concise, structured plans for tasks."
        )

    def plan(self, task: str, max_steps: int = 6) -> str:
        """Return a plan string for ``task``.

        The output is intentionally human-readable (bulleted steps). The
        orchestrator uses this text as an input to the execution layer.
        """
        prompt = f"""
You are a planning agent. Given the TASK below, produce a concise, ordered
execution plan with up to {max_steps} steps. Use short bullet points and be
actionable. Do not include extraneous commentary.

TASK:
{task}
"""
        raw = self.generate(prompt)

        # normalize bullets: ensure each line is meaningful
        lines: List[str] = [l.strip() for l in raw.splitlines() if l.strip()]
        # if the model returned paragraphs, join into bullets
        if not any(l.startswith(('-', '*')) for l in lines[:3]):
            lines = [f"- {l}" for l in lines]

        return "\n".join(lines)
