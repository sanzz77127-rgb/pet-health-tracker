import base64
import re
from google import genai

# Automatically picks up GEMINI_API_KEY from your terminal environment
import os
import streamlit as st
from google import genai

api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

def extract_text_from_image(uploaded_file):
    # Read uploaded image bytes and encode to base64
    image_bytes = uploaded_file.getvalue()
    encoded_image = base64.b64encode(image_bytes).decode("utf-8")
    mime_type = uploaded_file.type or "image/jpeg"

    # Ask Gemini to transcribe the prescription (handles both printed & handwritten text)
    interaction = client.interactions.create(
        model="gemini-helium",
        input=[
            {
                "type": "text",
                "text": (
                    "Transcribe all visible text from this veterinary prescription, "
                    "bill, or vaccination card accurately. Include dates, medicine/vaccine "
                    "names, dosages, and any next due date. Output plain text only."
                ),
            },
            {
                "type": "image",
                "data": encoded_image,
                "mime_type": mime_type,
            },
        ],
    )
    return interaction.output_text

def parse_vet_record(text):
    """Extracts dates, record type, and medicine/vaccine from transcribed text."""
    date_pattern = r'(\d{2}[/-]\d{2}[/-]\d{4}|\d{4}[/-]\d{2}[/-]\d{2})'
    text = text or ""
    dates = re.findall(date_pattern, text)
    visit_date = dates[0] if len(dates) >= 1 else ""
    next_due = dates[1] if len(dates) >= 2 else ""

    lower_text = text.lower()
    if any(w in lower_text for w in ["rabies", "vaccine", "vaccination", "booster", "dhpp", "fvrcp"]):
        record_type = "Vaccination"
    elif any(w in lower_text for w in ["tablet", "syrup", "mg", "ml", "dose", "deworm"]):
        record_type = "Prescription"
    else:
        record_type = "Vet Visit"

    keywords = ["rabies", "vaccine", "tablet", "syrup", "deworm", "mg", "ml", "capsule", "booster"]
    matched_lines = [line for line in text.splitlines() if any(k in line.lower() for k in keywords)]
    medicine_summary = ", ".join(matched_lines[:3]) if matched_lines else ""

    return {
        "visit_date": visit_date,
        "next_due_date": next_due,
        "record_type": record_type,
        "medicine_or_vaccine": medicine_summary,
        "raw_text": text
    }