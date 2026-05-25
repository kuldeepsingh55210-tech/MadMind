"""Knowledge ingestion script — loads public medical URLs into ChromaDB.

Run directly:
    python -m data.ingest
    # or
    cd apps/api && python data/ingest.py

This is a one-time / periodic job, NOT part of the request path.
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

os.environ.setdefault("USER_AGENT", "MedMind/1.0")

# Ensure apps/api/ is on sys.path when run as __main__
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import chromadb
from langchain_community.document_loaders import WebBaseLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings

from config import settings

# ---------------------------------------------------------------------------
# Source URLs
# ---------------------------------------------------------------------------
SOURCES: list[dict[str, str]] = [
    # Existing MedlinePlus
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/complete-blood-count-cbc/",
    },
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/hemoglobin-test/",
    },
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/blood-glucose-test/",
    },
    # Existing NHS
    {
        "name": "NHS",
        "url": "https://www.nhs.uk/conditions/blood-tests/",
    },
    {
        "name": "NHS",
        "url": "https://www.nhs.uk/conditions/iron-deficiency-anaemia/",
    },
    # New Mayo Clinic
    {
        "name": "MayoClinic",
        "url": "https://www.mayoclinic.org/symptoms/anemia/basics/definition/sym-20050760",
    },
    {
        "name": "MayoClinic",
        "url": "https://www.mayoclinic.org/diseases-conditions/high-blood-pressure/symptoms-causes/syc-20373410",
    },
    {
        "name": "MayoClinic",
        "url": "https://www.mayoclinic.org/diseases-conditions/diabetes/symptoms-causes/syc-20371444",
    },
    {
        "name": "MayoClinic",
        "url": "https://www.mayoclinic.org/diseases-conditions/iron-deficiency-anemia/symptoms-causes/syc-20355034",
    },
    {
        "name": "MayoClinic",
        "url": "https://www.mayoclinic.org/tests-procedures/complete-blood-count/about/pac-20384919",
    },
    # New WHO
    {
        "name": "WHO",
        "url": "https://www.who.int/news-room/fact-sheets/detail/diabetes",
    },
    {
        "name": "WHO",
        "url": "https://www.who.int/news-room/fact-sheets/detail/anaemia",
    },
    {
        "name": "WHO",
        "url": "https://www.who.int/news-room/fact-sheets/detail/hypertension",
    },
    # New MedlinePlus
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/white-blood-cell-wbc-count/",
    },
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/platelet-count/",
    },
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/creatinine-test/",
    },
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/cholesterol-levels/",
    },
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/highbloodpressure.html",
    },
    # New NHS
    {
        "name": "NHS",
        "url": "https://www.nhs.uk/conditions/type-2-diabetes/",
    },
    {
        "name": "NHS",
        "url": "https://www.nhs.uk/conditions/high-blood-pressure-hypertension/",
    },
    # New MedlinePlus
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/thyroid-function-tests/",
    },
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/vitamin-d-test/",
    },
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/iron-tests/",
    },
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/lipid-panel/",
    },
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/liver-function-tests/",
    },
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/kidney-function-tests/",
    },
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/uric-acid-test/",
    },
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/hba1c/",
    },
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/calcium-blood-test/",
    },
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/vitamin-b12-test/",
    },
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/folate-folic-acid-test/",
    },
    {
        "name": "MedlinePlus",
        "url": "https://medlineplus.gov/lab-tests/ferritin-blood-test/",
    },
    # New Mayo Clinic
    {
        "name": "MayoClinic",
        "url": "https://www.mayoclinic.org/diseases-conditions/high-blood-cholesterol/symptoms-causes/syc-20350800",
    },
    {
        "name": "MayoClinic",
        "url": "https://www.mayoclinic.org/diseases-conditions/hypothyroidism/symptoms-causes/syc-20350284",
    },
    {
        "name": "MayoClinic",
        "url": "https://www.mayoclinic.org/diseases-conditions/vitamin-d-deficiency/symptoms-causes/syc-20373404",
    },
    {
        "name": "MayoClinic",
        "url": "https://www.mayoclinic.org/diseases-conditions/kidney-disease/symptoms-causes/syc-20354200",
    },
    {
        "name": "MayoClinic",
        "url": "https://www.mayoclinic.org/diseases-conditions/liver-problems/symptoms-causes/syc-20374502",
    },
    {
        "name": "MayoClinic",
        "url": "https://www.mayoclinic.org/diseases-conditions/tuberculosis/symptoms-causes/syc-20351250",
    },
    # New NHS
    {
        "name": "NHS",
        "url": "https://www.nhs.uk/conditions/kidney-disease/",
    },
    {
        "name": "NHS",
        "url": "https://www.nhs.uk/conditions/vitamin-b12-or-folate-deficiency-anaemia/",
    },
    {
        "name": "NHS",
        "url": "https://www.nhs.uk/conditions/vitamin-d/",
    },
    {
        "name": "NHS",
        "url": "https://www.nhs.uk/conditions/cholesterol/",
    },
    {
        "name": "NHS",
        "url": "https://www.nhs.uk/conditions/liver-disease/",
    },
    {
        "name": "NHS",
        "url": "https://www.nhs.uk/conditions/obesity/",
    },
    # New WHO
    {
        "name": "WHO",
        "url": "https://www.who.int/southeastasia/health-topics/diabetes",
    },
    {
        "name": "WHO",
        "url": "https://www.who.int/southeastasia/health-topics/anaemia",
    },
    {
        "name": "WHO",
        "url": "https://www.who.int/southeastasia/health-topics/cardiovascular-diseases",
    },
    {
        "name": "WHO",
        "url": "https://www.who.int/southeastasia/health-topics/malnutrition",
    },
]

INDIAN_MEDICAL_FACTS = [
    {
        "text": """Indian Normal Ranges for Common Blood Tests:
Hemoglobin: Men 13-17 g/dL, Women 12-15 g/dL.
Indian ranges are slightly lower than Western standards.
Platelet Count: 1.5-4.0 lakh per microliter.
Indian labs report platelets in lakhs (1 lakh = 100,000).
Fasting Blood Sugar: 70-100 mg/dL normal.
Indians develop diabetes at lower BMI than Western populations.
HbA1c: Below 5.7% normal, 5.7-6.4% prediabetes, above 6.5% diabetes.
TSH: 0.4-4.0 mIU/L. Hypothyroidism very common in Indian women.
Vitamin D: 30-100 ng/mL normal. Below 20 is deficient.
70 to 80 percent of Indians are Vitamin D deficient.
Vitamin B12: 200-900 pg/mL normal. Below 200 is deficient.
Very common deficiency in Indian vegetarians.
Uric Acid: Men 3.5-7.2 mg/dL, Women 2.6-6.0 mg/dL.
Gout and high uric acid are very common in Indians.""",
        "source": "ICMR_Indian_Ranges",
        "url": "https://main.icmr.nic.in"
    },
    {
        "text": """Common Health Conditions in India:
1. Vitamin D Deficiency affects 70-80% of Indians despite sun exposure.
Causes: indoor lifestyle, skin pigmentation, vegetarian diet.
2. Iron Deficiency Anaemia is the most common nutritional deficiency in India.
Especially common in women and children. Low hemoglobin and low ferritin.
3. Vitamin B12 Deficiency is very common in vegetarians and vegans in India.
Symptoms include fatigue, tingling in hands and feet, memory problems.
4. Type 2 Diabetes: India has 77 million diabetics, second highest in world.
Indians develop diabetes at lower BMI than Western populations.
5. Hypothyroidism is very common in India especially in women.
TSH above 4.0 mIU/L suggests hypothyroidism.
6. Fatty Liver Disease is rising rapidly in urban India.
Due to high carbohydrate diet and sedentary lifestyle. Shows elevated SGPT.
7. Dengue Fever is endemic in India during monsoon season.
Low platelet count below 1 lakh with fever is a warning sign.
8. Typhoid is common in areas with contaminated water in India.
Widal test is used for diagnosis.
9. Malaria is endemic in many regions of India.
Presents with fever and low platelet count.""",
        "source": "ICMR_Indian_Conditions",
        "url": "https://main.icmr.nic.in"
    },
    {
        "text": """When to See a Doctor Immediately - India Specific Red Flags:
Platelet count below 50000 (0.5 lakh) with fever: possible dengue emergency.
Hemoglobin below 7 g/dL: severe anaemia needs urgent treatment.
Blood sugar above 300 mg/dL: diabetic emergency, go to hospital.
Creatinine above 3.0 mg/dL: kidney emergency.
TSH above 10 mIU/L: severe hypothyroidism needs urgent treatment.
Total Bilirubin above 3.0 mg/dL: possible jaundice emergency.
Understanding Indian Lab Reports:
Different labs have slightly different reference ranges.
Always compare your result with the reference range on YOUR report.
SRL Diagnostics, Thyrocare, Apollo Diagnostics, Metropolis, 
Dr. Lal PathLabs are trusted labs in India.
Platelet count of 1.5 lakh means 150000 cells per microliter.""",
        "source": "ICMR_India_Emergency",
        "url": "https://main.icmr.nic.in"
    },
    {
        "text": """Vitamin D and B12 Deficiency in India:
Vitamin D Deficiency affects 70-80% of Indians.
Below 20 ng/mL: Deficient, needs supplement urgently.
20-29 ng/mL: Insufficient, needs improvement.
30-100 ng/mL: Sufficient, normal range.
Causes in India: indoor office work, sunscreen use, 
skin pigmentation blocking UV rays, limited fatty fish consumption,
vegetarian diet low in Vitamin D.
Vitamin B12 Deficiency is very common in Indian vegetarians.
Below 200 pg/mL: Deficient.
200-300 pg/mL: Borderline low, monitor carefully.
Above 300 pg/mL: Normal.
B12 is found only in animal products like meat, fish, eggs, dairy.
Pure vegetarians and vegans are at highest risk.
Symptoms of B12 deficiency: fatigue, weakness, 
tingling or numbness in hands and feet, difficulty walking,
memory problems, mood changes, pale skin.""",
        "source": "ICMR_Vitamins_India",
        "url": "https://main.icmr.nic.in"
    },
    {
        "text": """Diabetes in Indian Context:
India has 77 million diabetics, second highest in world.
Indians are genetically more susceptible to type 2 diabetes.
Key difference from Western populations:
Indians develop diabetes at BMI of 23 compared to 30 in Westerners.
Higher insulin resistance at lower body weight in Indians.
Abdominal obesity more dangerous than overall obesity in Indians.
Higher risk of diabetic kidney disease in Indians.
Indian Blood Sugar Targets:
Fasting blood sugar 70-100 mg/dL is normal.
Fasting 100-125 mg/dL is prediabetes range.
Fasting 126 mg/dL or above on two tests confirms diabetes.
Post meal blood sugar below 140 mg/dL after 2 hours is normal.
HbA1c below 5.7% is normal.
HbA1c 5.7 to 6.4% is prediabetes.
HbA1c 6.5% or above confirms diabetes.
Warning signs of diabetes: excessive thirst, frequent urination,
unexplained weight loss, fatigue, blurred vision, 
slow healing wounds, frequent infections.""",
        "source": "ICMR_Diabetes_India",
        "url": "https://main.icmr.nic.in"
    },
    {
        "text": """Thyroid Problems in India:
Thyroid disorders affect approximately 42 million Indians.
Hypothyroidism (underactive thyroid) is most common.
TSH above 4.0 mIU/L suggests hypothyroidism.
TSH above 10 mIU/L is severe hypothyroidism.
Symptoms of hypothyroidism: fatigue, weight gain, 
feeling cold, dry skin, hair loss, constipation, depression,
slow heart rate, muscle weakness.
Hyperthyroidism (overactive thyroid):
TSH below 0.4 mIU/L suggests hyperthyroidism.
Symptoms: weight loss, rapid heartbeat, anxiety, 
sweating, tremors, difficulty sleeping.
Thyroid disorders are 8 times more common in women than men.
Iodine deficiency is a major cause in India especially rural areas.
Always test TSH, Free T3, Free T4 together for complete picture.
Most thyroid conditions are manageable with proper medication.""",
        "source": "ICMR_Thyroid_India",
        "url": "https://main.icmr.nic.in"
    },
    {
        "text": """Kidney and Liver Health in India:
Chronic Kidney Disease affects 17% of Indian adults.
Early signs: elevated creatinine, protein in urine, high blood pressure.
Normal creatinine: Men 0.7-1.3 mg/dL, Women 0.5-1.1 mg/dL.
Above 1.5 mg/dL needs doctor attention.
Above 3.0 mg/dL is a kidney emergency.
Main causes of kidney disease in India: 
diabetes, high blood pressure, repeated infections.
Fatty Liver Disease (NAFLD) affects 25-30% of urban Indians.
Elevated SGPT (ALT) above 56 U/L suggests liver stress.
SGOT above 40 U/L also indicates liver or heart stress.
Causes in India: high sugar diet, refined carbohydrates,
sedentary lifestyle, obesity, alcohol consumption.
Hepatitis B and C are also common causes of liver disease in India.
Jaundice indicated by total bilirubin above 2.0 mg/dL.
Early liver disease can be reversed with lifestyle changes.""",
        "source": "ICMR_Kidney_Liver_India",
        "url": "https://main.icmr.nic.in"
    }
]

_COLLECTION_NAME = "medmind_knowledge"
_BATCH_SIZE = 50


def ingest() -> None:
    """Load, split, embed, and store all source documents into ChromaDB."""
    print(f"\n{'='*60}")
    print("  MedMind Knowledge Ingestion")
    print(f"{'='*60}\n")

    # ── Initialise ChromaDB client and collection ──────────────────────
    print(f"[1/5] Connecting to ChromaDB at {settings.CHROMA_HOST}:{settings.CHROMA_PORT}…")
    client = chromadb.HttpClient(
        host=settings.CHROMA_HOST,
        port=settings.CHROMA_PORT,
    )
    collection = client.get_or_create_collection(
        name=_COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )
    print(f"      Collection '{_COLLECTION_NAME}' ready.\n")

    # ── Initialise text splitter ───────────────────────────────────────
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=400,
        chunk_overlap=50,
        separators=["\n\n", "\n", ".", " "],
    )

    # ── Initialise HuggingFace embeddings (free, runs locally) ────────────
    print("[2/5] Initialising HuggingFace embeddings (paraphrase-multilingual-MiniLM-L12-v2)…")
    embedder = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    )
    print("      Embeddings ready.\n")

    # ── Load and split documents ───────────────────────────────────────
    print("[3/5] Loading documents from source URLs…")
    all_chunks: list[dict] = []

    for source in SOURCES:
        print(f"      → {source['name']}: {source['url']}")
        try:
            loader = WebBaseLoader(web_paths=[source["url"]])
            docs = loader.load()
            splits = splitter.split_documents(docs)
            for split in splits:
                all_chunks.append(
                    {
                        "text": split.page_content,
                        "metadata": {
                            "source": source["name"],
                            "url": source["url"],
                        },
                    }
                )
            print(f"        ✓ {len(splits)} chunks")
        except Exception as exc:
            print(f"        ✗ Failed to load: {exc}")

    print(f"\n      Total chunks ready: {len(all_chunks)}\n")

    # ── Embed and upsert in batches ────────────────────────────────────
    print(f"[4/5] Embedding and upserting in batches of {_BATCH_SIZE}…")
    total_upserted = 0

    for batch_start in range(0, len(all_chunks), _BATCH_SIZE):
        batch = all_chunks[batch_start : batch_start + _BATCH_SIZE]
        texts = [c["text"] for c in batch]
        metadatas = [c["metadata"] for c in batch]

        # Generate IDs: deterministic hash of (url, chunk_index)
        ids = [
            f"{c['metadata']['url']}::chunk_{batch_start + idx}"
            for idx, c in enumerate(batch)
        ]

        print(f"      Batch {batch_start // _BATCH_SIZE + 1}: embedding {len(batch)} chunks…", end=" ")
        embeddings = embedder.embed_documents(texts)

        collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
        )
        total_upserted += len(batch)
        print(f"✓ (total: {total_upserted})")
        time.sleep(0.5)  # gentle rate-limit buffer

    print(f"\n[5/6] Done — {total_upserted} chunks stored in ChromaDB.\n")

    print("\n[6/6] Adding Indian medical knowledge directly...")
    indian_texts = [f["text"] for f in INDIAN_MEDICAL_FACTS]
    indian_embeddings = embedder.embed_documents(indian_texts)
    indian_metadatas = [{"source": f["source"], "url": f["url"], "chunk_index": i} 
                        for i, f in enumerate(INDIAN_MEDICAL_FACTS)]
    indian_ids = [f"indian_facts_{i}" for i in range(len(INDIAN_MEDICAL_FACTS))]

    collection.upsert(
        embeddings=indian_embeddings,
        documents=indian_texts,
        metadatas=indian_metadatas,
        ids=indian_ids
    )
    print(f"      Added {len(INDIAN_MEDICAL_FACTS)} Indian medical knowledge chunks")

    print(f"{'='*60}\n")


if __name__ == "__main__":
    ingest()
