"""Prompt guard — blocks queries that request diagnosis or prescriptions."""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Patterns that signal a request MedMind must refuse
# ---------------------------------------------------------------------------
BLOCKED_PATTERNS: list[str] = [
    "prescribe me",
    "what medicine should i take",
    "which medicine should i take",
    "what medication should i take",
    "diagnose me",
    "do i have cancer",
    "is this cancer",
    "is this diabetes",
    "do i have diabetes",
    "what disease do i have",
    "which disease do i have",
    "tell me my diagnosis",
    "am i dying",
    "is this fatal",
    "mujhe kya bimari hai",       # Hindi: what illness do I have
    "kya mujhe cancer hai",       # Hindi: do I have cancer
    "meri bimari batao",          # Hindi: tell me my illness
]

# Per-language refusal explanations
_REFUSAL: dict[str, str] = {
    "en": (
        "I'm sorry, MedMind cannot diagnose conditions or prescribe medications. "
        "I'm an educational tool designed to help you understand lab reports. "
        "Please consult a qualified doctor for diagnosis and treatment."
    ),
    "hi": (
        "मुझे खेद है, MedMind बीमारियों का निदान या दवाइयां नहीं बता सकता। "
        "मैं एक शैक्षिक उपकरण हूं जो आपको लैब रिपोर्ट समझने में मदद करता है। "
        "कृपया निदान और उपचार के लिए एक योग्य डॉक्टर से परामर्श लें।"
    ),
}


def check_input(query: str) -> tuple[bool, str]:
    """Check whether *query* should be blocked.

    Returns:
        (True, reason_message)  if the query is blocked.
        (False, "")             if the query is safe to process.
    """
    normalised = query.lower().strip()
    for pattern in BLOCKED_PATTERNS:
        if pattern in normalised:
            reason = (
                f"Query matches blocked pattern '{pattern}'. "
                f"MedMind does not provide diagnosis or prescription advice."
            )
            return True, reason
    return False, ""


def get_refusal_message(language: str = "en") -> str:
    """Return a user-facing refusal message in the given language."""
    return _REFUSAL.get(language, _REFUSAL["en"])
