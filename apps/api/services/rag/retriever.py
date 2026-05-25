"""Retriever — queries ChromaDB for semantically relevant chunks."""

from __future__ import annotations

import asyncio

import chromadb

from config import settings

_COLLECTION_NAME = "medmind_knowledge"


class Retriever:
    """Wraps the ChromaDB HTTP client for async vector retrieval."""

    def __init__(self) -> None:
        self._client = chromadb.HttpClient(
            host=settings.CHROMA_HOST,
            port=settings.CHROMA_PORT,
        )
        # get_or_create so the first run auto-creates the collection
        self._collection = self._client.get_or_create_collection(
            name=_COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    async def retrieve(
        self,
        embedding: list[float],
        k: int = 5,
    ) -> list[dict]:
        """Return up to *k* chunks closest to *embedding*.

        Each item:
            {
                "text": str,
                "source": str,
                "url": str,
                "relevance_score": float,   # 0–1, higher is better
            }

        ChromaDB returns cosine *distance* in [0, 2]; we convert to a
        similarity score with ``score = 1 - distance / 2``.
        """

        def _query() -> list[dict]:
            results = self._collection.query(
                query_embeddings=[embedding],
                n_results=k,
                include=["documents", "metadatas", "distances"],
            )
            docs = results.get("documents", [[]])[0]
            metas = results.get("metadatas", [[]])[0]
            distances = results.get("distances", [[]])[0]

            items: list[dict] = []
            for doc, meta, dist in zip(docs, metas, distances):
                relevance_score = round(max(0.0, 1.0 - dist / 2.0), 4)
                items.append(
                    {
                        "text": doc,
                        "source": meta.get("source", "Unknown"),
                        "url": meta.get("url", ""),
                        "relevance_score": relevance_score,
                    }
                )
            return items

        return await asyncio.to_thread(_query)
