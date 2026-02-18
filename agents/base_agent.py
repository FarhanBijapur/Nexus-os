"""
Base agent abstraction for the Nexus OS project.

Agents encapsulate a specific role (e.g., "research assistant", "planner")
and delegate language generation to the shared LLM helper in `core.llm`.
"""

from __future__ import annotations

from dataclasses import dataclass

from core.llm import generate_response


@dataclass
class BaseAgent:
    """
    Base class for all agents.

    Attributes:
        name: Human-friendly name for the agent.
        role: High-level description of what the agent is responsible for.
    """

    name: str
    role: str

    def generate(self, prompt: str) -> str:
        """
        Generate a response for a given prompt, using the shared LLM helper.

        The agent's role is prefixed to the prompt to give the model more
        context about how it should behave.
        """
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("prompt must be a non-empty string.")

        role_context = f"Role: {self.role}\n\n"
        full_prompt = role_context + prompt
        return generate_response(full_prompt)

