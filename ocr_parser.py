import os
import re
from datetime import date

import streamlit as st
from PIL import Image
from google import genai


def extract_text_from_image(uploaded_file):
    """Transcribes handwritten and printed text from a vet prescription or vaccination card."""
    api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    # Resize large phone photos so upload and OCR are fast
    img = Image.open(uploaded_file)
    img.thumbnail((1600, 1600))

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[
            "Transcribe all handwritten and printed text from this veterinary prescription or vaccination card accurately. Return only the transcribed text.",
            img,
        ],
    )
    return response.text or ""


def parse_vet_record(text):
    """Extracts dates, record type, medication, dosage, and notes from transcribed text."""
    text = text or ""

    date_pattern = r'(\d{2}[/-]\d{2}[/-]\d{4}|\d{4}[/-]\d{2}[/-]\d{2})'
    dates = re.findall(date_pattern, text)
    visit_date = dates[0] if len(dates) >= 1 else str(date.today())
    next_due = dates[1] if len(dates) >= 2 else ""

    lower_text = text.lower()
    if any(w in lower_text for w in ["rabies", "vaccine", "vaccination", "booster", "dhpp", "fvrcp"]):
        record_type = "Vaccination"
    elif any(w in lower_text for w in ["tablet", "syrup", "mg", "ml", "dose", "deworm", "inj"]):
        record_type = "Prescription"
    else:
        record_type = "Vet Visit"

    # Extract medication and dosage lines if present
    med_lines = []
    dosage_matches = re.findall(r'\b\d+(?:\.\d+)?\s*(?:mg|ml|g|drops?|tabs?|tablets?)\b', text, flags=re.IGNORECASE)
    for line in text.splitlines():
        if any(k in line.lower() for k in ["inj", "tab", "syrup", "cap", "vaccine", "mg", "ml", "rabies"]):
            med_lines.append(line.strip())

    medication = "; ".join(med_lines[:3]) if med_lines else ""
    dosage = ", ".join(dict.fromkeys(dosage_matches[:5])) if dosage_matches else ""

    notes = text.strip()
    if next_due:
        notes = f"Next Due: {next_due}\n\n{notes}"

    return {
        "visit_date": visit_date,
        "record_type": record_type,
        "medication": medication,
        "dosage": dosage,
        "notes": notes,
    }