"""
Research agent for Nexus OS.

This agent is responsible for performing lightweight, on-demand research
using Wikipedia as a primary source and returning concise factual
summaries.
"""

from __future__ import annotations

from typing import Optional

import wikipedia

from agents.base_agent import BaseAgent


class ResearchAgent(BaseAgent):
    """
    Agent dedicated to topic research using Wikipedia.
    """

    def __init__(self) -> None:
        super().__init__(
            name="ResearchAgent",
            role=(
                "You are responsible for researching topics using reliable "
                "sources and returning factual information."
            ),
        )

    def research(self, topic: str) -> str:
        """
        Perform research on a given topic using Wikipedia.

        The method:
        - Searches for the topic.
        - Selects the top search result.
        - Fetches a summary for that page.
        - Limits the summary to approximately 500 words.

        Errors are handled gracefully and surfaced as explanatory messages.
        """
        if not isinstance(topic, str) or not topic.strip():
            raise ValueError("topic must be a non-empty string.")

        print("[ResearchAgent] Researching:", topic)

        try:
            page_title = self._get_top_search_result(topic)
            if page_title is None:
                return (
                    f"No Wikipedia results found for topic: '{topic}'. "
                    "Try using a more specific query."
                )

            summary = wikipedia.summary(page_title, auto_suggest=False)
            limited_summary = self._limit_words(summary, max_words=500)

            print("[ResearchAgent] Research complete")
            return limited_summary
        except wikipedia.exceptions.DisambiguationError as exc:
            options_preview = ", ".join(exc.options[:5])
            return (
                f"The topic '{topic}' is ambiguous on Wikipedia. "
                f"Some possible matches include: {options_preview}."
            )
        except wikipedia.exceptions.PageError:
            return (
                f"Wikipedia could not find a page matching the topic: '{topic}'. "
                "Please refine your query."
            )
        except Exception as exc:  # pragma: no cover - defensive
            return f"An error occurred while performing research: {exc}"

    @staticmethod
    def _get_top_search_result(topic: str) -> Optional[str]:
        """Return the top Wikipedia search result for the given topic, if any."""
        results = wikipedia.search(topic)
        if not results:
            return None
        return results[0]

    @staticmethod
    def _limit_words(text: str, max_words: int) -> str:
        """
        Limit text to approximately `max_words` words.

        Words beyond the limit are discarded, and an ellipsis is appended.
        """
        words = text.split()
        if len(words) <= max_words:
            return text
        limited = " ".join(words[:max_words])
        return limited + "..."

