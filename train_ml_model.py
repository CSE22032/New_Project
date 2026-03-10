# New_Project/train_ml_model.py

import pandas as pd
import numpy as np
import os
import pickle
import random
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import MultiLabelBinarizer

# -----------------------------
# Load CSV Files
# -----------------------------
base_dir = os.path.join(os.path.dirname(__file__), "data")

diseases_df = pd.read_csv(os.path.join(base_dir, "diseases.csv"))
disease_symptoms_df = pd.read_csv(os.path.join(base_dir, "disease_symptoms.csv"))
symptoms_df = pd.read_csv(os.path.join(base_dir, "symptoms.csv"))

# Map symptom_id -> name
symptom_map = {
    row["symptom_id"]: str(row["name"]).strip().lower()
    for _, row in symptoms_df.iterrows()
}

grouped = disease_symptoms_df.groupby("disease_id")

X_data = []
y_data = []

# -----------------------------
# Synthetic Data Generation
# -----------------------------
for _, disease_row in diseases_df.iterrows():

    disease_id = disease_row["disease_id"]
    disease_name = disease_row["name"]

    if disease_id not in grouped.groups:
        continue

    symptom_list = []

    for _, row in grouped.get_group(disease_id).iterrows():
        sid = row["symptom_id"]
        if sid in symptom_map:
            symptom_list.append(symptom_map[sid])

    if len(symptom_list) < 2:
        continue

    # Generate synthetic subsets
    for _ in range(50):  # increase for better learning
        subset_size = random.randint(2, len(symptom_list))
        subset = random.sample(symptom_list, subset_size)

        X_data.append(subset)
        y_data.append(disease_name)

# -----------------------------
# Encode Symptoms
# -----------------------------
mlb = MultiLabelBinarizer()
X_encoded = mlb.fit_transform(X_data)

# -----------------------------
# Train Model
# -----------------------------
model = RandomForestClassifier(
    n_estimators=300,
    max_depth=None,
    random_state=42
)

model.fit(X_encoded, y_data)

# -----------------------------
# Save Model
# -----------------------------
os.makedirs("model", exist_ok=True)

pickle.dump(model, open("model/disease_model.pkl", "wb"))
pickle.dump(mlb, open("model/symptom_encoder.pkl", "wb"))

print("Improved ML model trained successfully.")