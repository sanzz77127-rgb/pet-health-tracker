import base64
import os
import time
import pandas as pd
import streamlit as st
from datetime import date

from db import init_db, add_pet, get_pets, add_record, get_records, delete_pet
from ocr_parser import extract_text_from_image, parse_vet_record

# Page setup with purple heart icon
st.set_page_config(
    page_title="Smart Pet Health Record Tracker",
    page_icon="💜",
    layout="wide"
)

# Initialize database
init_db()

# Helper to always find images inside the same folder as app.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def get_image_base64(filename):
    path = os.path.join(BASE_DIR, filename)
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

def add_custom_theme(image_file="bg.png"):
    encoded = get_image_base64(image_file)
    st.markdown(f"""
    <style>
        .stApp {{
            background-image: linear-gradient(rgba(15, 10, 30, 0.55), rgba(15, 10, 30, 0.55)), url("data:image/png;base64,{encoded}");
            background-size: cover;
            background-position: bottom center;
            background-attachment: fixed;
        }}

        /* Translucent sidebar */
        section[data-testid="stSidebar"] {{
            background-color: rgba(25, 18, 48, 0.78) !important;
        }}

        /* Make headings stand out nicely */
        h1, h2, h3 {{
            color: #f3e8ff !important;
        }}

        /* Change tab text color when clicked/selected or hovered */
        button[data-baseweb="tab"][aria-selected="true"] p,
        button[data-baseweb="tab"]:hover p {{
            color: #c084fc !important;
        }}

        /* Change the underline bar under the active tab to purple */
        [data-baseweb="tab-highlight"] {{
            background-color: #c084fc !important;
        }}
    </style>
    """, unsafe_allow_html=True)

def show_peeking_dog(image_file="dog_peek.png", title="Add a New Pet🐾"):
    encoded = get_image_base64(image_file)
    st.markdown(f"""
    <div style="position: relative; margin-top: 20px; margin-bottom: -14px; text-align: left; padding-left: 8px; z-index: 2;">
        <img src="data:image/png;base64,{encoded}" style="width: 78px; display: block; position: relative; z-index: 3; margin-bottom: -35px; margin-left: -5px;">
        <h3 style="color: #f3e8ff; margin: 0; font-size: 1.35rem; font-weight: 700;">{title}</h3>
    </div>
    """, unsafe_allow_html=True)

# Apply theme
add_custom_theme("bg.png")
def show_splash_screen():
    if "app_loaded" not in st.session_state:
        st.session_state.app_loaded = True
        dog_b64 = get_image_base64("dog_peek.png")
        placeholder = st.empty()

        placeholder.markdown(f"""
        <style>
            .splash-screen {{
                position: fixed;
                top: 0;
                left: 0;
                width: 100vw;
                height: 100vh;
                background: linear-gradient(135deg, #1e1238 0%, #3b1d6e 50%, #1a1030 100%);
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                z-index: 999999;
                color: #f3e8ff;
                font-family: sans-serif;
            }}
            .splash-dog {{
                width: 130px;
                margin-bottom: -14px;
                animation: bounce 1.1s infinite ease-in-out;
            }}
            .splash-text {{
                font-size: 1.4rem;
                font-weight: 700;
                letter-spacing: 0.5px;
                color: #e9d5ff;
                margin-top: 12px;
            }}
            .splash-sub {{
                font-size: 0.95rem;
                color: #c084fc;
                margin-top: 6px;
            }}
            @keyframes bounce {{
                0%, 100% {{ transform: translateY(0); }}
                50% {{ transform: translateY(-14px); }}
            }}
        </style>
        <div class="splash-screen">
            <img src="data:image/png;base64,{dog_b64}" class="splash-dog">
            <div class="splash-text">💜 Smart Pet Health Record Tracker</div>
            <div class="splash-sub">Fetching paws & records... 🐾</div>
        </div>
        """, unsafe_allow_html=True)

        time.sleep(2.2)  # How long the loading screen stays (in seconds)
        placeholder.empty()

show_splash_screen()

# Main Header
st.title("💜 Smart Pet Health Record Tracker")
st.caption("Track pet profiles, vaccinations, and auto-scan vet prescriptions using AI Vision OCR.")

# Sidebar: Add a New Pet
with st.sidebar:
    show_peeking_dog("dog_peek.png", "Add a New Pet🐾")
    with st.form("add_pet_form", clear_on_submit=True):
        name = st.text_input("Pet Name")
        species = st.selectbox("Species", ["Dog", "Cat", "Bird", "Rabbit", "Other"])
        breed = st.text_input("Breed")
        age = st.number_input("Age (years)", min_value=0.0, step=0.5, format="%.2f")
        weight = st.number_input("Weight (kg)", min_value=0.0, step=0.5, format="%.2f")
        submitted = st.form_submit_button("Save Pet")

        if submitted:
            if name.strip():
                add_pet(name.strip(), species, breed.strip(), age, weight)
                st.success(f"Added {name.strip()}!")
                st.rerun()
            else:
                st.warning("Please enter a pet name.")

# Load pets from database
pets = get_pets()

if not pets:
    st.info("No pets added yet. Use the sidebar on the left to add your first pet! 🐾")
else:
    pet_options = {f"{p[1]} ({p[2]} - {p[3]})": p[0] for p in pets}
    selected_label = st.selectbox("Select Pet", list(pet_options.keys()))
    selected_pet_id = pet_options[selected_label]

    if st.button("Delete Selected Pet"):
        delete_pet(selected_pet_id)
        st.success("Pet deleted!")
        st.rerun()

    tab1, tab2 = st.tabs(["📷 Scan Vet Record (AI OCR)", "📋 Health Timeline"])

    with tab1:
        st.subheader("Upload a Prescription or Vaccination Card")
        uploaded_file = st.file_uploader("Upload image (PNG, JPG, JPEG)", type=["png", "jpg", "jpeg"])

        if uploaded_file is not None:
            st.image(uploaded_file, caption="Uploaded Vet Record", use_container_width=True)

            if st.button("Extract & Save Record"):
                st.write("⏳ Step 1: Sending image to Gemini OCR...")
                raw_text = extract_text_from_image(uploaded_file)
                st.write("✅ Step 2: OCR finished! Parsing text...")
                extracted = parse_vet_record(raw_text)
                st.write("💾 Step 3: Saving to MongoDB Atlas...")

                visit_date = extracted.get("visit_date", str(date.today()))
                record_type = extracted.get("record_type", "Prescription")
                medication = extracted.get("medication", "")
                dosage = extracted.get("dosage", "")
                notes = extracted.get("notes", "")

                add_record(selected_pet_id, visit_date, record_type, medication, dosage, notes)
                st.success("Health record scanned and saved!")
                st.json(extracted)

    with tab2:
        st.subheader("Saved Health Records")
        records = get_records(selected_pet_id)

        if records:
            df = pd.DataFrame(
                records,
                columns=["Visit Date", "Type", "Medication", "Dosage", "Notes"]
            )
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No health records saved for this pet yet. Upload one in the Scan tab!")