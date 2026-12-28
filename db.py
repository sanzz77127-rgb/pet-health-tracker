import os
import streamlit as st
from bson import ObjectId
from pymongo import MongoClient

MONGO_URI = os.environ.get("MONGO_URI") or st.secrets.get("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client["pet_health_tracker"]
pets_col = db["pets"]
records_col = db["records"]

def init_db():
    pass

def add_pet(name, species, breed, age, weight):
    pets_col.insert_one({
        "name": name,
        "species": species,
        "breed": breed,
        "age": age,
        "weight": weight,
    })

def get_pets():
    pets = []
    for p in pets_col.find():
        pets.append((
            str(p["_id"]),
            p.get("name", ""),
            p.get("species", ""),
            p.get("breed", ""),
            p.get("age", 0),
            p.get("weight", 0),
        ))
    return pets

def delete_pet(pet_id):
    pets_col.delete_one({"_id": ObjectId(pet_id)})
    records_col.delete_many({"pet_id": str(pet_id)})

def add_record(pet_id, visit_date, record_type, medication, dosage, notes):
    records_col.insert_one({
        "pet_id": str(pet_id),
        "visit_date": str(visit_date),
        "record_type": record_type,
        "medication": medication,
        "dosage": dosage,
        "notes": notes,
    })

def get_records(pet_id):
    records = []
    for r in records_col.find({"pet_id": str(pet_id)}):
        records.append((
            r.get("visit_date", ""),
            r.get("record_type", ""),
            r.get("medication", ""),
            r.get("dosage", ""),
            r.get("notes", ""),
        ))
    return records