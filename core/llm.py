"""
Centralized Groq LLM client for the Nexus OS project.

This module is responsible for:
- Loading the Groq API key from the environment (via `.env`)
- Creating a reusable, singleton-style Groq client
- Exposing a simple `generate_response(prompt: str) -> str` helper

The goal is to provide a small, production-friendly abstraction around
the Groq chat completion API so that the rest of the codebase does not
need to know about low-level client details.
"""

from __future__ import annotations

import os
from typing import Optional

from dotenv import load_dotenv
from groq import Groq

# Load environment variables from a `.env` file if present.
# This is safe to call multiple times and is a no-op if the file is missing.
load_dotenv()

DEFAULT_MODEL = "llama-3.3-70b-versatile"
DEFAULT_TEMPERATURE: float = 0.2
MAX_TOKENS: int = 1024

_client: Optional[Groq] = None


class LLMConfigurationError(RuntimeError):
    """Raised when the LLM cannot be configured correctly (e.g., missing API key)."""


class LLMGenerationError(RuntimeError):
    """Raised when the LLM call fails or returns an unexpected response."""


def _get_api_key() -> str:
    """
    Fetch the Groq API key from the environment.

    Returns:
        The API key string.

    Raises:
        LLMConfigurationError: If the key is missing or empty.
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise LLMConfigurationError(
            "GROQ_API_KEY is not set. Create a `.env` file with "
            "`GROQ_API_KEY=<your_api_key>` or export it in your environment."
        )
    return api_key


def get_llm_client() -> Groq:
    """
    Return a singleton Groq client instance.

    The client is created lazily and re-used across calls, which is more
    efficient in long-running processes.
    """
    global _client
    if _client is None:
        api_key = _get_api_key()
        _client = Groq(api_key=api_key)
    return _client


def generate_response(prompt: str) -> str:
    """
    Generate a completion from the configured Groq LLM.

    Args:
        prompt: The user prompt to send to the model.

    Returns:
        The text content of the model's response.

    Raises:
        LLMConfigurationError: If the client cannot be configured.
        LLMGenerationError: If the request fails or returns no content.
    """
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("prompt must be a non-empty string.")

    client = get_llm_client()

    system_message = (
        "You are a reliable, production-grade AI assistant embedded in a modular "
        "Python application called Nexus OS. Provide clear, concise, and accurate "
        "responses, and avoid unsafe or speculative behavior."
    )

    try:
        completion = client.chat.completions.create(
            model=DEFAULT_MODEL,
            temperature=DEFAULT_TEMPERATURE,
            max_tokens=MAX_TOKENS,
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": prompt},
            ],
        )
    except Exception as exc:  # pragma: no cover - defensive, depends on external service
        raise LLMGenerationError(f"LLM request failed: {exc}") from exc

    if not completion or not getattr(completion, "choices", None):
        raise LLMGenerationError("LLM response contained no choices.")

    message = completion.choices[0].message
    content = getattr(message, "content", None)

    if not content:
        raise LLMGenerationError("LLM response message had no content.")

    return content

