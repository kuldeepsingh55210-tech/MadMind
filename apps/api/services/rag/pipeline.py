"""RAG Pipeline — the single entry-point for all AI query processing.

Flow:
    1. Prompt guard  → block unsafe queries immediately
    2. Emergency detector → short-circuit with 112 guidance
    3. Embed query → vector via OpenAI
    4. Retrieve chunks → ChromaDB semantic search
    5. Build context string
    6. Generate answer → GPT-4o with safety system prompt
    7. Filter output → regex sanitisation + disclaimer
    8. Build citations (relevance > 0.4)
    9. Return RAGResponse dataclass
"""

from __future__ import annotations

from dataclasses import dataclass, field

from services.rag.embedder import Embedder
from services.rag.generator import Generator
from services.rag.retriever import Retriever
from services.safety.emergency_detector import EMERGENCY_MSG, detect_emergency
from services.safety.filter import filter_output
from services.safety.prompt_guard import check_input, get_refusal_message

# ---------------------------------------------------------------------------
# Response dataclass
# ---------------------------------------------------------------------------


@dataclass
class RAGResponse:
    """Structured response returned by the RAG pipeline."""

    answer: str
    citations: list[dict] = field(default_factory=list)
    emergency: bool = False
    language: str = "en"
    confidence: str = "medium"  # "high", "medium", "low"


# ---------------------------------------------------------------------------
# Singleton service instances (created once at import time)
# ---------------------------------------------------------------------------
embedder = Embedder()
retriever = Retriever()
generator = Generator()


def calculate_confidence(chunks: list[dict]) -> str:
    if not chunks:
        return "low"
    top_score = chunks[0].get("relevance_score", 0)
    if top_score >= 0.70:
        return "high"
    elif top_score >= 0.50:
        return "medium"
    else:
        return "low"


# ---------------------------------------------------------------------------
# Public pipeline entrypoint
# ---------------------------------------------------------------------------


async def run(
    query: str,
    language: str = "en",
    report_context: str | None = None,
    history: list[dict] | None = None,
) -> RAGResponse:
    """Execute the full RAG pipeline and return a safe, grounded answer.

    Args:
        query:          The user's natural-language question.
        language:       Response language code ("en" or "hi").
        report_context: Optional extracted text from the user's uploaded report.
        history:        Prior conversation messages as ``{"role": ..., "content": ...}`` dicts.
    """
    history = history or []

    # ------------------------------------------------------------------
    # Step 1 — Prompt guard: block diagnosis / prescription requests
    # ------------------------------------------------------------------
    is_blocked, block_reason = check_input(query)
    if is_blocked:
        return RAGResponse(
            answer=get_refusal_message(language),
            citations=[],
            emergency=False,
            language=language,
        )

    # ------------------------------------------------------------------
    # Step 2 — Emergency detection: short-circuit with 112 guidance
    # ------------------------------------------------------------------
    is_emergency, _category = detect_emergency(query)
    if is_emergency:
        return RAGResponse(
            answer=EMERGENCY_MSG.get(language, EMERGENCY_MSG["en"]),
            citations=[],
            emergency=True,
            language=language,
        )

    try:
        # ------------------------------------------------------------------
        # Step 3 — Embed the query
        # ------------------------------------------------------------------
        embedding: list[float] = await embedder.embed(query)

        # ------------------------------------------------------------------
        # Step 4 — Retrieve semantically relevant chunks from ChromaDB
        # ------------------------------------------------------------------
        chunks: list[dict] = await retriever.retrieve(embedding, k=5)
        confidence = calculate_confidence(chunks)

        # ------------------------------------------------------------------
        # Step 5 — Build context string for the LLM
        # ------------------------------------------------------------------
        context_parts = [
            f"[{chunk['source']}]: {chunk['text']}" for chunk in chunks
        ]
        context = "\n\n".join(context_parts) if context_parts else ""

        # ------------------------------------------------------------------
        # Step 6 — Generate answer via GPT-4o
        # ------------------------------------------------------------------
        raw_answer: str = await generator.generate(
            query=query,
            context=context,
            report_context=report_context,
            language=language,
            history=history,
            confidence=confidence,
        )

        if confidence == "low":
            raw_answer = (
                "I have limited information on this specific topic. "
                "Here is what I can share, but please consult a "
                "doctor for accurate information.\n\n"
                + raw_answer
            )

        # ------------------------------------------------------------------
        # Step 7 — Filter output (regex sanitisation + disclaimer)
        # ------------------------------------------------------------------
        safe_answer: str = filter_output(raw_answer)

        # ------------------------------------------------------------------
        # Step 8 — Build citations (only high-confidence chunks)
        # ------------------------------------------------------------------
        citations = [
            {
                "source_name": chunk["source"],
                "source_url": chunk["url"],
                "chunk_text": chunk["text"],
                "relevance_score": chunk["relevance_score"],
            }
            for chunk in chunks
            if chunk["relevance_score"] > 0.4
        ]

        # ------------------------------------------------------------------
        # Step 9 — Return structured response
        # ------------------------------------------------------------------
        return RAGResponse(
            answer=safe_answer,
            citations=citations,
            emergency=False,
            language=language,
            confidence=confidence,
        )
    except Exception as e:
        import logging
        logging.error(f"RAG pipeline error: {e}")
        return RAGResponse(
            answer="I'm having trouble processing your request right now. Please try again in a moment.",
            citations=[],
            emergency=False,
            language=language,
            confidence="low"
        )
