# New_Project/data/loader.py

import pandas as pd
import os


def load_knowledge_base():

    base_dir = os.path.dirname(os.path.abspath(__file__))

    diseases_df = pd.read_csv(os.path.join(base_dir, "diseases.csv"))
    disease_symptoms_df = pd.read_csv(os.path.join(base_dir, "disease_symptoms.csv"))
    symptoms_df = pd.read_csv(os.path.join(base_dir, "symptoms.csv"))
    emergency_df = pd.read_csv(os.path.join(base_dir, "emergency_symptoms.csv"))

    diseases = []

    # Map symptom_id → normalized symptom name
    symptom_map = {
        row["symptom_id"]: str(row["name"]).strip().lower()
        for _, row in symptoms_df.iterrows()
    }

    # Group disease_symptoms by disease_id
    grouped = disease_symptoms_df.groupby("disease_id")

    for _, disease_row in diseases_df.iterrows():

        disease_id = disease_row["disease_id"]
        disease_name = str(disease_row["name"]).strip()

        symptoms_dict = {}

        if disease_id in grouped.groups:

            for _, row in grouped.get_group(disease_id).iterrows():

                symptom_id = row["symptom_id"]
                weight = row["weight"]

                if symptom_id in symptom_map:

                    symptom_name = symptom_map[symptom_id]
                    symptom_name = " ".join(symptom_name.split())

                    symptoms_dict[symptom_name] = weight

        diseases.append({
            "name": disease_name,
            "symptoms": symptoms_dict
        })

    # Emergency symptoms (safe load even if structure varies)
    emergency_symptoms = set()

    if "symptom_id" in emergency_df.columns:
        for _, row in emergency_df.iterrows():
            sid = row["symptom_id"]
            if sid in symptom_map:
                emergency_symptoms.add(symptom_map[sid])
    elif "name" in emergency_df.columns:
        for _, row in emergency_df.iterrows():
            emergency_symptoms.add(str(row["name"]).strip().lower())

    return diseases, emergency_symptoms