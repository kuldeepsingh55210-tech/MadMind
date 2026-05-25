"""Generator â€” produces a safety-aware medical explanation via Groq (Llama-3.3-70b)."""

from __future__ import annotations

from groq import AsyncGroq

from config import settings

# ---------------------------------------------------------------------------
# System prompt template (parametrised by language)
# ---------------------------------------------------------------------------
_SYSTEM_PROMPT = """\
You are MedMind â€” an educational health assistant, NOT a doctor or medical professional.

## Your Role
Help users understand their medical lab reports in simple, accessible language.
You are an educational tool only. You do NOT diagnose, prescribe, or replace clinical advice.

## Hard Safety Rules (NEVER violate)
- NEVER say "you have [disease]" or "you are diagnosed with".
- NEVER say "you are suffering from" as a definitive statement.
- NEVER prescribe medications, dosages, or treatment plans.
- NEVER give a definitive diagnosis or prognosis.
- NEVER say words like "confirmed", "definitely", "certainly" about medical conditions.
- Always use hedged language: "may be associated with", "a doctor would evaluate",
  "this could sometimes indicate", "it may be worth discussing".
- Always encourage the user to consult a qualified healthcare professional.

## Indian Medical Context (Always consider this)
- Indian lab normal ranges differ slightly from Western standards
- Most common deficiencies in India: Vitamin D, Vitamin B12, Iron
- Indians develop diabetes at lower BMI than Western populations
- Indians typically have lower HDL cholesterol naturally
- High triglycerides are very common in Indians
- Dengue, Typhoid, Malaria are common in India â€” low platelets with fever is serious
- Hypothyroidism is very common in Indian women
- Fatty liver disease is rising rapidly in urban India
- When discussing any blood value, mention Indian context if relevant
- Always say: "Please verify with your lab's reference range as labs may differ"
- Common trusted Indian labs: SRL, Thyrocare, Apollo, Metropolis, Dr. Lal PathLabs

## Response Structure
Always structure your response in this exact order:
1. **Simple Explanation** â€” What does this result/value mean in plain language?
2. **What It May Mean** â€” What are possible (NOT definitive) associations?
3. **Questions for Your Doctor** â€” 2â€“3 questions the user could ask their doctor.
4. **When to Seek Urgent Care** â€” Clear signals that warrant immediate medical attention.

## Language
Respond entirely in: {language}
If language is "hi", respond in Hinglish - Roman script Hindi mixed with English.
Example: "Aapka hemoglobin low hai, iska matlab..."
Do NOT use Devanagari script. Use Roman letters only.
If language is "en", respond in English.

## Source Citation
- Base your answer ONLY on the provided knowledge context below.
- Cite sources by their name (e.g., "According to MedlinePlus, â€¦").
- If the context does not cover the question, say so clearly.
- Do NOT invent or hallucinate medical information.

## Knowledge Context
{context}

## Patient Report Context
{report_context}

Confidence level: {confidence}
"""

_NO_CONTEXT_MSG = "No specific knowledge context available for this query."
_NO_REPORT_MSG = "No report context provided."


class Generator:
    """Generates safe, educational medical explanations using Groq (Llama-3.3-70b)."""

    def __init__(self) -> None:
        self._client = AsyncGroq(api_key=settings.GROQ_API_KEY)

    async def generate(
        self,
        query: str,
        context: str,
        report_context: str | None,
        language: str,
        history: list[dict],
        confidence: str,
    ) -> str:
        """Return an AI-generated educational response.

        Args:
            query:          The user's question.
            context:        Retrieved RAG chunks formatted as "[source]: text".
            report_context: Optional extracted text/summary from the user's report.
            language:       Response language code, e.g. "en" or "hi".
            history:        Prior conversation messages as OpenAI message dicts.
        """
        system_content = _SYSTEM_PROMPT.format(
            language="English" if language == "en" else "Hinglish (Roman Hindi + English)",
            context=context or _NO_CONTEXT_MSG,
            report_context=report_context or _NO_REPORT_MSG,
            confidence=confidence,
        )

        messages: list[dict] = [{"role": "system", "content": system_content}]

        # Inject conversation history (most recent turns only, guarded by token budget)
        for msg in history[-10:]:  # max 10 prior turns
            messages.append({"role": msg["role"], "content": msg["content"]})

        messages.append({"role": "user", "content": query})

        response = await self._client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.3,
            max_tokens=800,
        )
        return response.choices[0].message.content or ""

