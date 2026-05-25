"""Embedder — wraps HuggingFace sentence-transformers for async use."""

from __future__ import annotations

import asyncio

from langchain_huggingface import HuggingFaceEmbeddings


class Embedder:
    """Thin async wrapper around HuggingFaceEmbeddings.

    HuggingFaceEmbeddings is synchronous; we offload to a thread pool so we
    never block the event loop. Uses the free sentence-transformers model
    locally — no API key required.
    """

    def __init__(self) -> None:
        self._model = HuggingFaceEmbeddings(
            model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        )

    async def embed(self, text: str) -> list[float]:
        """Return the embedding vector for *text*."""
        return await asyncio.to_thread(self._model.embed_query, text)
