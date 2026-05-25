"""Output filter â€” sanitises AI responses to remove unsafe diagnostic language."""

from __future__ import annotations

import re

# ---------------------------------------------------------------------------
# Regex replacements for diagnostic over-confidence
# ---------------------------------------------------------------------------
DIAGNOSIS_REPLACEMENTS: list[tuple[str, str]] = [
    # Direct diagnosis statements
    (r"\byou have\b", "you may want to discuss with a doctor"),
    (r"\byou are suffering from\b", "these symptoms may sometimes be associated with"),
    (r"\byou are diagnosed\b", "a doctor would evaluate for"),
    (r"\byou've been diagnosed\b", "a doctor would evaluate for"),
    # Certainty qualifiers
    (r"\bconfirmed\b", "possible"),
    (r"\bdefinitely\b", "possibly"),
    (r"\bcertainly\b", "possibly"),
    (r"\bwithout doubt\b", "possibly"),
    # Prescriptive statements
    (r"\byou must take\b", "you may want to discuss with your doctor"),
    (r"\byou should take\b", "you may want to discuss with your doctor"),
    (r"\btake this medicine\b", "consult your doctor about medication options"),
]

# ---------------------------------------------------------------------------
# Medication trigger phrases â€” if found, prepend a warning
# ---------------------------------------------------------------------------
MEDICATION_TRIGGERS: list[str] = [
    "take this medicine",
    "take x mg",
    "take \d+ mg",
    "prescribe",
    "you should take",
    "recommended dose",
    "recommended dosage",
]

_MEDICATION_TRIGGER_RE = re.compile(
    "|".join(MEDICATION_TRIGGERS), flags=re.IGNORECASE
)

_MEDICATION_WARNING = (
    "\n\n> âš ï¸ **Medication Warning:** The above response may contain references to "
    "medications. MedMind cannot recommend or prescribe medicines. Always consult "
    "a licensed physician before taking any medication."
)

# ---------------------------------------------------------------------------
# Disclaimer appended to every response
# ---------------------------------------------------------------------------
DISCLAIMER = (
    "\n\n---\n"
    "⚠️ **Important Disclaimer:** This information is for "
    "educational purposes only. It is NOT a medical diagnosis. "
    "MedMind is not a licensed medical service. "
    "Please consult a qualified doctor for any health concerns. "
    "Do not make medical decisions based on this information.\n"
    "*Sources: MedlinePlus, NHS, WHO, Mayo Clinic*"
)

def filter_output(text: str) -> str:
    """Apply safety replacements and append the standard disclaimer.

    Steps:
        1. Apply all DIAGNOSIS_REPLACEMENTS via regex (case-insensitive).
        2. If medication triggers are detected, prepend a medication warning.
        3. Append DISCLAIMER unconditionally.
    """
    # Step 1 â€” regex replacements
    for pattern, replacement in DIAGNOSIS_REPLACEMENTS:
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)

    # Step 2 â€” medication warning
    if _MEDICATION_TRIGGER_RE.search(text):
        text = text + _MEDICATION_WARNING

    # Step 3 â€” disclaimer
    text = text + DISCLAIMER

    return text

