"""
MemoryAgent: thin wrapper around the existing VectorMemory store.

Provides a small, testable interface for storing and retrieving entries
and centralizes any memory-related behavior that an orchestrator would use.
"""

from __future__ import annotations

from typing import List, Optional

from memory.vector_store import VectorMemory


class MemoryAgent:
    """Wrapper around `VectorMemory` exposing simple store/retrieve APIs."""

    def __init__(self, store: Optional[VectorMemory] = None) -> None:
        # reuse an existing store if provided (keeps compatibility)
        self._store = store if store is not None else VectorMemory()

    def retrieve(self, query: str, k: int = 3) -> List[str]:
        """Return up to `k` relevant memories for `query`.

        If the underlying vector retrieval returns no results (or fewer than
        `k`), fall back to returning the most recent `k` memory entries. This
        improves conversational continuity when semantic search yields weak
        matches (e.g., at the start of a conversation or when embeddings are
        unavailable).
        """
        try:
            results = self._store.retrieve(query, k=k)
        except Exception:
            # defensive: don't let memory failures break orchestration
            results = []

        # If there are not enough semantic matches, augment with recent
        # memories to provide contextual continuity.
        if not results or len(results) < k:
            texts = getattr(self._store, "texts", [])
            # most-recent-first
            recent = list(reversed(texts))
            for mem in recent:
                if mem not in results:
                    results.append(mem)
                if len(results) >= k:
                    break

        return results

    def store(self, text: str) -> None:
        """Persist a text entry into memory (silently returns on bad input)."""
        try:
            self._store.store(text)
        except Exception:
            # swallow errors to keep orchestrator robust
            return
