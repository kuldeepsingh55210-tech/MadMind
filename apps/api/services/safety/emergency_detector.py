"""Emergency detector — identifies life-threatening situations in user input."""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Keyword patterns by clinical category
# ---------------------------------------------------------------------------
EMERGENCY_PATTERNS: dict[str, list[str]] = {
    "cardiac": [
        "chest pain",
        "chest tightness",
        "heart attack",
        "seene mein dard",       # Hindi: chest pain
        "left arm pain",
        "jaw pain",
        "palpitations",
        "dil ka dora",            # Hindi: heart attack
    ],
    "respiratory": [
        "cant breathe",
        "can't breathe",
        "cannot breathe",
        "breathing difficulty",
        "difficulty breathing",
        "saans nahi",             # Hindi: can't breathe
        "saans nahi aa raha",
        "choking",
        "lips turning blue",
        "nails turning blue",
        "shortness of breath",
    ],
    "neurological": [
        "stroke",
        "face drooping",
        "sudden vision loss",
        "sudden blindness",
        "loss of consciousness",
        "fainted",
        "seizure",
        "sudden severe headache",
        "paralysis",
        "ek taraf kamzori",       # Hindi: one-sided weakness
    ],
    "bleeding": [
        "severe bleeding",
        "blood not stopping",
        "coughing blood",
        "vomiting blood",
        "khoon aa raha",          # Hindi: blood is coming
        "bahut khoon",            # Hindi: lots of blood
        "rectal bleeding",
    ],
}

# ---------------------------------------------------------------------------
# Emergency response messages (per language)
# ---------------------------------------------------------------------------
EMERGENCY_MSG: dict[str, str] = {
    "en": (
        "⚠️ **This sounds like a medical emergency.**\n\n"
        "Please **call 112 (India emergency)** or go to the nearest emergency room immediately.\n\n"
        "Do NOT wait. Do NOT rely on this app for emergency guidance.\n\n"
        "_MedMind is an educational tool and cannot assist in emergencies._"
    ),
    "hi": (
        "⚠️ **यह एक चिकित्सा आपातकाल जैसा लगता है।**\n\n"
        "कृपया अभी **112 (भारत आपातकाल)** पर कॉल करें या निकटतम आपातकालीन कक्ष में जाएं।\n\n"
        "देर न करें। इस ऐप पर आपातकाल के लिए निर्भर न रहें।\n\n"
        "_MedMind एक शैक्षिक उपकरण है और आपातकाल में सहायता नहीं कर सकता।_"
    ),
}


def detect_emergency(text: str) -> tuple[bool, str | None]:
    """Scan *text* for emergency keywords.

    Returns:
        (True, category_name)  if an emergency keyword is detected.
        (False, None)          otherwise.
    """
    normalised = text.lower().strip()
    for category, keywords in EMERGENCY_PATTERNS.items():
        for kw in keywords:
            if kw in normalised:
                return True, category
    return False, None
