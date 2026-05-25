"""Report extractor â€” parses blood test values from raw report text with Indian context."""

import re

BLOOD_PARAMS = [
    # --- CBC GROUP ---
    {
        "name": "Hemoglobin",
        "aliases": ["hb", "haemoglobin", "hemoglobin"],
        "unit": "g/dL",
        "normal_low": 12.0,
        "normal_high": 17.0,
        "indian_note": "Indian ranges slightly lower than Western standards",
        "explanation": "Carries oxygen in your blood."
    },
    {
        "name": "WBC Count",
        "aliases": ["wbc", "tlc", "leucocyte", "white blood cell", "total leucocyte", "total wbc"],
        "unit": "K/uL",
        "normal_low": 4.0,
        "normal_high": 11.0,
        "explanation": "Fights infections and diseases."
    },
    {
        "name": "Platelet Count",
        "aliases": ["platelet", "plt"],
        "unit": "lakh/Î¼L",
        "normal_low": 1.5,
        "normal_high": 4.0,
        "indian_note": "Indian labs report in lakh/Î¼L",
        "explanation": "Helps in blood clotting."
    },
    {
        "name": "RBC Count",
        "aliases": ["rbc", "red blood cell"],
        "unit": "million/Î¼L",
        "normal_low": 3.8,
        "normal_high": 5.5,
        "explanation": "Red blood cells carry oxygen."
    },
    {
        "name": "Hematocrit/PCV",
        "aliases": ["hematocrit", "pcv"],
        "unit": "%",
        "normal_low": 36.0,
        "normal_high": 52.0,
        "explanation": "Proportion of red blood cells in your blood."
    },
    {
        "name": "MCV",
        "aliases": ["mcv"],
        "unit": "fL",
        "normal_low": 80.0,
        "normal_high": 100.0,
        "explanation": "Average size of your red blood cells."
    },
    {
        "name": "MCH",
        "aliases": ["mch"],
        "unit": "pg",
        "normal_low": 27.0,
        "normal_high": 33.0,
        "explanation": "Average amount of hemoglobin per red blood cell."
    },
    {
        "name": "MCHC",
        "aliases": ["mchc"],
        "unit": "g/dL",
        "normal_low": 31.5,
        "normal_high": 36.0,
        "explanation": "Concentration of hemoglobin in red blood cells."
    },
    {
        "name": "Neutrophils",
        "aliases": ["neutrophil", "neut"],
        "unit": "%",
        "normal_low": 40.0,
        "normal_high": 70.0,
        "explanation": "First responders to bacterial infections."
    },
    {
        "name": "Lymphocytes",
        "aliases": ["lymphocyte", "lymph"],
        "unit": "%",
        "normal_low": 20.0,
        "normal_high": 40.0,
        "explanation": "Crucial for fighting viral infections."
    },
    {
        "name": "Eosinophils",
        "aliases": ["eosinophil", "eos"],
        "unit": "%",
        "normal_low": 1.0,
        "normal_high": 6.0,
        "indian_note": "Higher in India due to parasitic infections",
        "explanation": "Fights parasitic infections and involved in allergies."
    },
    {
        "name": "Monocytes",
        "aliases": ["monocyte"],
        "unit": "%",
        "normal_low": 2.0,
        "normal_high": 8.0,
        "explanation": "Helps break down bacteria."
    },
    {
        "name": "ESR",
        "aliases": ["esr"],
        "unit": "mm/hr",
        "normal_low": 0.0,
        "normal_high": 20.0,
        "explanation": "A general marker of inflammation in the body."
    },
    {
        "name": "CRP",
        "aliases": ["crp", "c-reactive protein"],
        "unit": "mg/L",
        "normal_low": 0.0,
        "normal_high": 5.0,
        "explanation": "Measures general levels of inflammation in your body."
    },

    # --- BLOOD SUGAR GROUP ---
    {
        "name": "Fasting Blood Glucose",
        "aliases": ["fasting glucose", "fbg", "fbs", "fasting blood sugar"],
        "unit": "mg/dL",
        "normal_low": 70.0,
        "normal_high": 100.0,
        "indian_note": "Indians develop diabetes at lower BMI than Western populations",
        "explanation": "Measures blood sugar after fasting."
    },
    {
        "name": "Post-Prandial Glucose",
        "aliases": ["ppbs", "pp glucose", "2hr ppbs"],
        "unit": "mg/dL",
        "normal_low": 70.0,
        "normal_high": 140.0,
        "explanation": "Measures blood sugar after a meal."
    },
    {
        "name": "HbA1c",
        "aliases": ["hba1c", "glycated hemoglobin", "a1c"],
        "unit": "%",
        "normal_low": 4.0,
        "normal_high": 5.6,
        "indian_note": "Indians may have higher HbA1c at same glucose levels",
        "explanation": "Average blood sugar level over the past 2-3 months."
    },
    {
        "name": "Random Blood Glucose",
        "aliases": ["rbs", "random blood sugar"],
        "unit": "mg/dL",
        "normal_low": 70.0,
        "normal_high": 140.0,
        "explanation": "Measures blood sugar at any time of day."
    },

    # --- LIPID PROFILE GROUP ---
    {
        "name": "Total Cholesterol",
        "aliases": ["cholesterol"],
        "unit": "mg/dL",
        "normal_low": 0.0,
        "normal_high": 200.0,
        "explanation": "Total amount of cholesterol in your blood."
    },
    {
        "name": "LDL Cholesterol",
        "aliases": ["ldl", "ldl cholesterol"],
        "unit": "mg/dL",
        "normal_low": 0.0,
        "normal_high": 100.0,
        "explanation": "Known as 'bad' cholesterol."
    },
    {
        "name": "HDL Cholesterol",
        "aliases": ["hdl", "hdl cholesterol"],
        "unit": "mg/dL",
        "normal_low": 40.0,
        "normal_high": 60.0,
        "indian_note": "Indians typically have lower HDL cholesterol",
        "explanation": "Known as 'good' cholesterol."
    },
    {
        "name": "Triglycerides",
        "aliases": ["triglyceride", "tg"],
        "unit": "mg/dL",
        "normal_low": 0.0,
        "normal_high": 150.0,
        "indian_note": "High triglycerides very common in Indians",
        "explanation": "A type of fat found in your blood."
    },

    # --- THYROID GROUP ---
    {
        "name": "TSH",
        "aliases": ["tsh", "thyroid stimulating hormone"],
        "unit": "mIU/L",
        "normal_low": 0.4,
        "normal_high": 4.0,
        "indian_note": "Hypothyroidism very common in India especially women",
        "explanation": "Regulates thyroid hormone production."
    },
    {
        "name": "T3",
        "aliases": ["t3", "triiodothyronine"],
        "unit": "ng/dL",
        "normal_low": 80.0,
        "normal_high": 200.0,
        "explanation": "A hormone produced by the thyroid."
    },
    {
        "name": "T4",
        "aliases": ["t4", "thyroxine"],
        "unit": "Î¼g/dL",
        "normal_low": 5.0,
        "normal_high": 12.0,
        "explanation": "The main hormone produced by the thyroid gland."
    },
    {
        "name": "Free T3",
        "aliases": ["free t3", "ft3"],
        "unit": "pg/mL",
        "normal_low": 2.3,
        "normal_high": 4.2,
        "explanation": "Active form of T3 available to tissues."
    },
    {
        "name": "Free T4",
        "aliases": ["free t4", "ft4"],
        "unit": "ng/dL",
        "normal_low": 0.8,
        "normal_high": 1.8,
        "explanation": "Active form of T4 available to tissues."
    },

    # --- KIDNEY FUNCTION GROUP ---
    {
        "name": "Creatinine",
        "aliases": ["creat", "s.creatinine", "serum creatinine", "creatinine"],
        "unit": "mg/dL",
        "normal_low": 0.5,
        "normal_high": 1.3,
        "explanation": "Waste product filtered by kidneys; indicates kidney function."
    },
    {
        "name": "Blood Urea Nitrogen",
        "aliases": ["bun", "urea"],
        "unit": "mg/dL",
        "normal_low": 7.0,
        "normal_high": 25.0,
        "explanation": "Amount of urea nitrogen in blood; evaluates kidney function."
    },
    {
        "name": "Uric Acid",
        "aliases": ["uric acid", "sua"],
        "unit": "mg/dL",
        "normal_low": 2.6,
        "normal_high": 7.2,
        "indian_note": "Gout and high uric acid very common in Indians",
        "explanation": "Waste product; high levels can cause gout or kidney stones."
    },

    # --- LIVER FUNCTION GROUP ---
    {
        "name": "SGOT/AST",
        "aliases": ["sgot", "ast"],
        "unit": "U/L",
        "normal_low": 10.0,
        "normal_high": 40.0,
        "explanation": "Enzyme found mostly in the liver and heart."
    },
    {
        "name": "SGPT/ALT",
        "aliases": ["sgpt", "alt"],
        "unit": "U/L",
        "normal_low": 7.0,
        "normal_high": 56.0,
        "indian_note": "Fatty liver very common in Indians",
        "explanation": "Enzyme found mostly in the liver; best test for detecting hepatitis."
    },
    {
        "name": "Alkaline Phosphatase",
        "aliases": ["alp", "alk phos"],
        "unit": "U/L",
        "normal_low": 44.0,
        "normal_high": 147.0,
        "explanation": "Enzyme found in liver and bones."
    },
    {
        "name": "Total Bilirubin",
        "aliases": ["total bilirubin", "t.bili"],
        "unit": "mg/dL",
        "normal_low": 0.1,
        "normal_high": 1.2,
        "explanation": "Waste product from breakdown of red blood cells."
    },
    {
        "name": "Albumin",
        "aliases": ["albumin", "s.albumin"],
        "unit": "g/dL",
        "normal_low": 3.5,
        "normal_high": 5.0,
        "explanation": "Main protein in blood produced by the liver."
    },

    # --- VITAMINS & MINERALS GROUP ---
    {
        "name": "Vitamin D",
        "aliases": ["vit d", "25-oh vitamin d", "25 hydroxy", "vitamin d"],
        "unit": "ng/mL",
        "normal_low": 30.0,
        "normal_high": 100.0,
        "indian_note": "70-80% Indians are Vitamin D deficient",
        "explanation": "Important for bone health and immune function."
    },
    {
        "name": "Vitamin B12",
        "aliases": ["vit b12", "cobalamin", "vitamin b12"],
        "unit": "pg/mL",
        "normal_low": 200.0,
        "normal_high": 900.0,
        "indian_note": "Very common deficiency in Indian vegetarians",
        "explanation": "Crucial for nerve function and blood cell formation."
    },
    {
        "name": "Serum Iron",
        "aliases": ["s.iron", "iron", "serum iron"],
        "unit": "Î¼g/dL",
        "normal_low": 50.0,
        "normal_high": 170.0,
        "explanation": "Measures the amount of iron in your blood."
    },
    {
        "name": "Ferritin",
        "aliases": ["serum ferritin", "ferritin"],
        "unit": "ng/mL",
        "normal_low": 12.0,
        "normal_high": 300.0,
        "indian_note": "Iron deficiency anaemia most common in India",
        "explanation": "Measures the body's iron stores."
    },
    {
        "name": "Calcium",
        "aliases": ["s.calcium", "calcium"],
        "unit": "mg/dL",
        "normal_low": 8.5,
        "normal_high": 10.5,
        "explanation": "Important for bone health, muscle and nerve function."
    },
    {
        "name": "Sodium",
        "aliases": ["na+", "serum sodium", "sodium"],
        "unit": "mEq/L",
        "normal_low": 135.0,
        "normal_high": 145.0,
        "explanation": "Electrolyte that helps regulate water balance."
    },
    {
        "name": "Potassium",
        "aliases": ["k+", "serum potassium", "potassium"],
        "unit": "mEq/L",
        "normal_low": 3.5,
        "normal_high": 5.0,
        "explanation": "Electrolyte vital for cell function and heart rhythm."
    },

    # --- INDIA-SPECIFIC GROUP ---
    {
        "name": "Dengue NS1 Antigen",
        "aliases": ["dengue ns1", "ns1 antigen", "dengue"],
        "unit": "qualitative",
        "normal_low": None,
        "normal_high": None,
        "indian_note": "Common in India during monsoon season",
        "explanation": "Tests for the presence of the dengue virus."
    },
    {
        "name": "Malaria Antigen",
        "aliases": ["malaria antigen", "pf antigen", "malaria"],
        "unit": "qualitative",
        "normal_low": None,
        "normal_high": None,
        "indian_note": "Endemic in many Indian regions",
        "explanation": "Tests for the presence of malaria parasites."
    },
    {
        "name": "Typhoid Widal",
        "aliases": ["widal", "typhoid"],
        "unit": "titre",
        "normal_low": None,
        "normal_high": None,
        "indian_note": "Common in India due to contaminated water",
        "explanation": "Tests for typhoid fever antibodies."
    }
]

_VALUE_RE = re.compile(r"(\d{1,3}(?:,\d{2,3})*(?:\.\d+)?|\d+(?:\.\d+)?)")

def _normalize_value(raw: str) -> float:
    """Remove commas from Indian number format: 1,50,000 -> 150000"""
    return float(raw.replace(",", ""))

def extract_blood_values(text: str) -> list[dict]:
    """Scan *text* for recognised blood test parameters and return structured data."""
    results = []
    text_lower = text.lower()

    for param in BLOOD_PARAMS:
        name = param["name"]
        aliases = param["aliases"]
        unit = param["unit"]
        normal_low = param.get("normal_low")
        normal_high = param.get("normal_high")
        explanation = param.get("explanation", "")
        indian_note = param.get("indian_note", "")

        # Try to find a match for any of the aliases
        matched = False
        value = None

        for alias in aliases:
            # Look for alias followed by some text (up to 80 chars) to find a value
            # Use lookahead instead of \b for aliases ending in special chars
            escaped_alias = re.escape(alias.lower())
            if alias.endswith('+') or alias.endswith('-'):
                pattern = rf"{escaped_alias}[^\n]{{0,80}}"
            else:
                pattern = rf"\b{escaped_alias}\b[^\n]{{0,80}}"
            match = re.search(pattern, text_lower)
            if match:
                snippet = match.group(0)
                # Remove the alias itself from snippet to avoid matching its numbers
                alias_end = len(alias)
                snippet_after_alias = snippet[alias_end:]
                
                value_match = None
                for vm in _VALUE_RE.finditer(snippet_after_alias):
                    # Skip the first number if it is immediately followed by a colon (e.g. index/age labels)
                    suffix = snippet_after_alias[vm.end():].lstrip()
                    if suffix.startswith(':'):
                        continue
                    value_match = vm
                    break

                if value_match:
                    value = _normalize_value(value_match.group(1))
                    matched = True
                    break

        if not matched:
            continue

        status = "normal"
        if normal_low is None or normal_high is None:
            status = "qualitative"
        else:
            if name == "WBC Count":
                if value < 4.0:
                    status = "low"
                elif value > 30.0:
                    status = "critical_high"
                elif value > 11.0:
                    status = "high"
            else:
                if value < 0.5 * normal_low:
                    status = "critical_low"
                elif value < normal_low:
                    status = "low"
                elif value > 2.0 * normal_high:
                    status = "critical_high"
                elif value > normal_high:
                    status = "high"

            # Special Cases
            if name == "Vitamin D" and value < 20.0:
                status = "deficient"
            elif name == "Vitamin B12" and value < 200.0:
                status = "deficient"
            elif name == "HbA1c":
                if 5.7 <= value <= 6.4:
                    status = "prediabetes"
                elif value > 6.4:
                    status = "high"

        result_item = {
            "name": name,
            "value": value if value is not None else "Detected",
            "unit": unit,
            "normal_range": f"{normal_low}-{normal_high}" if normal_low is not None else "Negative",
            "status": status,
            "explanation": explanation
        }
        
        if indian_note:
            result_item["indian_note"] = indian_note

        results.append(result_item)

    return results

def get_risk_level(blood_values: list[dict]) -> str:
    """Determine overall risk level from extracted blood values."""
    if not blood_values:
        return "low"
        
    has_high = False
    has_medium = False
    
    for val in blood_values:
        status = val.get("status", "normal")
        if status in ["critical_low", "critical_high", "deficient"]:
            has_high = True
        elif status in ["low", "high", "prediabetes"]:
            has_medium = True
            
    if has_high:
        return "high"
    if has_medium:
        return "medium"
    return "low"

