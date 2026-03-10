import pandas as pd
import os

# Absolute project path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

raw_file = os.path.join(BASE_DIR, "raw_data", "DiseaseAndSymptoms.csv")
data_folder = os.path.join(BASE_DIR, "data")

os.makedirs(data_folder, exist_ok=True)

print("Reading from:", raw_file)
print("Writing to:", data_folder)

# Load dataset
df = pd.read_csv(raw_file)

# Take first 100 diseases only (for testing)
df = df

diseases = []
symptoms_set = set()
disease_symptom_rows = []

for index, row in df.iterrows():

    disease_id = f"D{index+1:04}"
    disease_name = str(row["Disease"]).strip()

    diseases.append([disease_id, disease_name, "General", "Moderate"])

    for col in df.columns:
        if "Symptom" in col:
            symptom = row[col]

            if pd.notna(symptom):
                symptom_clean = symptom.strip().lower().replace("_", " ")
                symptoms_set.add(symptom_clean)
                disease_symptom_rows.append([disease_id, symptom_clean, 3])

# Save diseases.csv
pd.DataFrame(
    diseases,
    columns=["disease_id", "name", "category", "severity"]
).to_csv(os.path.join(data_folder, "diseases.csv"), index=False)

# Save symptoms.csv
symptom_rows = []
for i, s in enumerate(sorted(symptoms_set)):
    symptom_rows.append([f"S{i+1:04}", s, "General"])

pd.DataFrame(
    symptom_rows,
    columns=["symptom_id", "name", "category"]
).to_csv(os.path.join(data_folder, "symptoms.csv"), index=False)

# Map symptom name → ID
symptom_map = {row[1]: row[0] for row in symptom_rows}

mapped_rows = []
for d_id, symptom_name, weight in disease_symptom_rows:
    mapped_rows.append([d_id, symptom_map[symptom_name], weight])

pd.DataFrame(
    mapped_rows,
    columns=["disease_id", "symptom_id", "weight"]
).to_csv(os.path.join(data_folder, "disease_symptoms.csv"), index=False)

print("Conversion completed successfully.")