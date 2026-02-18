"""
Vector semantic memory for Nexus OS with graceful degradation.

This module attempts to use FAISS and SentenceTransformer for fast,
vector-indexed semantic memory. Both are optional; if one or both are
missing, the class falls back to a simple in-memory text list and very
basic substring search so the rest of the application continues to work
without heavy dependencies. Persistence still functions using pickle.

Previous behavior assumed that `faiss` and
`sentence_transformers` were installed which caused import errors when the
dependencies were not available (e.g. in CI or lightweight installs). The
new implementation handles those cases and exposes convenience helpers.
"""

from __future__ import annotations

import os
import pickle
import re
from typing import List

# optional dependencies
try:
    import faiss  # type: ignore[import]
    FAISS_AVAILABLE = True
except ImportError:  # pragma: no cover - environment dependent
    FAISS_AVAILABLE = False

import numpy as np

try:
    from sentence_transformers import SentenceTransformer  # type: ignore[import]
    EMBEDDING_AVAILABLE = True
except ImportError:  # pragma: no cover - environment dependent
    EMBEDDING_AVAILABLE = False


class VectorMemory:
    """Semantic memory store.

    The implementation attempts to use FAISS + SentenceTransformer for
    semantically indexed vectors but gracefully degrades to a simple text-
    only store when those dependencies are missing. The public methods are
    intentionally minimal so other modules don't need to know about the
    underlying storage mechanics.
    """

    def __init__(self) -> None:
        # filesystem paths are relative to this file rather than the
        # current working directory. This avoids issues when the package is
        # imported from a different location (e.g. during tests).
        base = os.path.dirname(os.path.abspath(__file__))
        self._index_path = os.path.join(base, "faiss.index")
        self._texts_path = os.path.join(base, "texts.pkl")
        os.makedirs(base, exist_ok=True)

        # prepare embedding model if available
        if EMBEDDING_AVAILABLE:
            self._model = SentenceTransformer("all-MiniLM-L6-v2")
            self._dimension = self._model.get_sentence_embedding_dimension()
        else:
            self._model = None
            self._dimension = 0

        # load existing memory if we have all of the required pieces
        if FAISS_AVAILABLE and EMBEDDING_AVAILABLE and os.path.exists(self._index_path) and os.path.exists(self._texts_path):
            self._index = faiss.read_index(self._index_path)
            with open(self._texts_path, "rb") as f:
                self._texts = pickle.load(f)
            print("[Memory] Loaded existing memory")
        else:
            if FAISS_AVAILABLE and EMBEDDING_AVAILABLE:
                self._index = faiss.IndexFlatL2(self._dimension)
            else:
                self._index = None
            self._texts: List[str] = []
            if not (FAISS_AVAILABLE and EMBEDDING_AVAILABLE):
                print("[Memory] Initialized new memory (faiss/embeddings unavailable)")
            else:
                print("[Memory] Initialized new memory")

    # =====================================================
    # PUBLIC HELPERS
    # =====================================================

    def __len__(self) -> int:
        """Return number of stored text entries."""
        return len(self._texts)

    @property
    def count(self) -> int:
        """Alias for :meth:`__len__`."""
        return len(self._texts)

    @property
    def texts(self) -> List[str]:
        """Return a *copy* of the raw text list for inspection.

        The copy prevents callers from accidentally mutating internal state.
        """
        return list(self._texts)

    # =====================================================
    # STORE MEMORY (SANITIZED)
    # =====================================================

    def store(self, text: str) -> None:
        if not isinstance(text, str) or not text.strip():
            return

        clean_text = self._sanitize(text)

        # add to vector index only when available
        if FAISS_AVAILABLE and EMBEDDING_AVAILABLE and self._index is not None:
            embedding = self._encode(clean_text)
            self._index.add(embedding)

        self._texts.append(clean_text)
        self._save()
        print("[Memory] Stored clean memory")

    # =====================================================
    # RETRIEVE MEMORY
    # =====================================================

    def retrieve(self, query: str, k: int = 3) -> List[str]:
        if not query or not self._texts:
            return []

        # if vector search is available use it, otherwise fall back to
        # simple substring matching (case insensitive)
        if FAISS_AVAILABLE and EMBEDDING_AVAILABLE and self._index is not None:
            embedding = self._encode(query)
            k = min(k, len(self._texts))
            distances, indices = self._index.search(embedding, k)
            results: List[str] = []
            for idx in indices[0]:
                if 0 <= idx < len(self._texts):
                    results.append(self._texts[idx])
        else:
            lowered = query.lower()
            results = [t for t in self._texts if lowered in t.lower()]
            results = results[:k]

        print(f"[Memory] Retrieved {len(results)} memories")
        return results

    # =====================================================
    # CLEAR MEMORY (SAFE)
    # =====================================================

    def clear(self):
        if FAISS_AVAILABLE and EMBEDDING_AVAILABLE:
            self._index = faiss.IndexFlatL2(self._dimension)
        else:
            self._index = None
        self._texts = []
        self._save()
        print("[Memory] Cleared")

    # =====================================================
    # INTERNAL SAVE
    # =====================================================

    def _save(self):
        # write index if present
        if FAISS_AVAILABLE and self._index is not None:
            faiss.write_index(self._index, self._index_path)
        with open(self._texts_path, "wb") as f:
            pickle.dump(self._texts, f)

    # =====================================================
    # SANITIZER
    # =====================================================

    def _sanitize(self, text: str) -> str:
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    # =====================================================
    # ENCODER
    # =====================================================

    def _encode(self, text: str):
        """Return a vector representation for ``text``."""
        if not EMBEDDING_AVAILABLE or self._model is None:
            return np.zeros((1, self._dimension), dtype="float32")
        embedding = self._model.encode([text])
        return np.array(embedding).astype("float32")
