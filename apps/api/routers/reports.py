"""Reports router — PDF upload, text extraction, and AI explanation."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request, UploadFile

from middleware.rate_limiter import limiter
from services.parsers.pdf_parser import extract_text, get_pdf_info
from services.parsers.report_extractor import extract_blood_values
from services.rag import pipeline

router = APIRouter(prefix="/reports", tags=["reports"])

_DISCLAIMER = (
    "This report analysis is for educational purposes only and does not "
    "constitute medical advice, diagnosis, or treatment. Always consult a "
    "qualified healthcare professional regarding your lab results."
)


@router.post("/upload")
@limiter.limit("3/hour")
async def upload_report(request: Request, file: UploadFile):
    """Accept a PDF lab report, extract blood values, and return an AI explanation.

    Returns:
        blood_values:  List of detected parameters with status and normal range.
        explanation:   AI-generated plain-language explanation (safety-filtered).
        citations:     Knowledge sources that grounded the explanation.
        emergency:     True if emergency keywords were detected.
        disclaimer:    Standard medical disclaimer.
    """
    # ── Validate file type ──────────────────────────────────────────────
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed.",
        )

    # ── Read bytes ──────────────────────────────────────────────────────
    content: bytes = await file.read()

    # Check file size (max 10MB)
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="File too large. Maximum size is 10MB."
        )

    # Check magic bytes for PDF
    if not content.startswith(b'%PDF'):
        raise HTTPException(
            status_code=400,
            detail="Invalid file. Only PDF files are allowed."
        )

    # ── Extract text from PDF ───────────────────────────────────────────
    raw_text, ocr_used = extract_text(content)
    pdf_info = get_pdf_info(content)

    # ── Parse blood values from text ────────────────────────────────────
    blood_values: list[dict] = extract_blood_values(raw_text)

    # ── Build report context string for the RAG pipeline ────────────────
    if blood_values:
        context_lines = [
            f"{v['name']}: {v['value']} {v['unit']} "
            f"(normal: {v['normal_range']}, status: {v['status']})"
            for v in blood_values
        ]
        report_context = "\n".join(context_lines)
    else:
        report_context = raw_text[:2000]  # fallback: first 2000 chars of raw text

    # ── Run RAG pipeline ─────────────────────────────────────────────────
    result = await pipeline.run(
        query="Please explain my blood report values in simple terms.",
        language="en",
        report_context=report_context,
        history=[],
    )

    return {
        "blood_values": blood_values,
        "explanation": result.answer,
        "citations": result.citations,
        "emergency": result.emergency,
        "disclaimer": _DISCLAIMER,
        "ocr_used": ocr_used,
        "pdf_info": pdf_info,
        "text_length": len(raw_text),
    }
