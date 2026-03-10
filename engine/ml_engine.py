# New_Project/engine/ml_engine.py

import pickle
import numpy as np

# Load trained model
model = pickle.load(open("model/disease_model.pkl", "rb"))
mlb = pickle.load(open("model/symptom_encoder.pkl", "rb"))

def predict_disease(profile):

    symptom_names = [s["name"] for s in profile["symptoms"]]

    # Transform to encoded vector
    X = mlb.transform([symptom_names])

    # Get probabilities
    probabilities = model.predict_proba(X)[0]
    classes = model.classes_

    results = list(zip(classes, probabilities))

    # Sort descending
    results = sorted(results, key=lambda x: x[1], reverse=True)

    # Convert to percentage
    results = [(d, round(p * 100, 2)) for d, p in results]

    return results[:10]