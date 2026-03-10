# New_Project/app.py

from flask import Flask, render_template, request
from engine.reasoning import (
    score_diseases,
    normalize_scores,
    generate_explanations,
    check_emergency
)
from engine.ml_engine import predict_disease
from data.loader import load_knowledge_base

app = Flask(__name__)

# Load knowledge base once
diseases, emergency_symptoms = load_knowledge_base()

# Extract all unique symptoms for dropdown
all_symptoms = sorted({
    s for d in diseases for s in d["symptoms"]
})


# -------------------------------------------------
# Home Route
# -------------------------------------------------
@app.route("/")
def home():
    return render_template("index.html", symptoms=all_symptoms)


# -------------------------------------------------
# Prediction Route
# -------------------------------------------------
@app.route("/predict", methods=["POST"])
def predict():

    age = request.form.get("age")
    gender = request.form.get("gender")
    symptoms_input = request.form.get("symptoms", "")
    mode = request.form.get("mode", "rule")

    symptom_lines = symptoms_input.strip().split("\n")
    parsed_symptoms = []

    # ---------------------------------------------
    # Parse Symptoms
    # ---------------------------------------------
    for line in symptom_lines:

        line = line.strip()

        if not line:
            continue

        parts = line.split(":")

        if len(parts) != 3:
            return "Invalid symptom format. Use: symptom:severity:days"

        name = parts[0].strip().lower()
        name = " ".join(name.split())

        try:
            severity = int(parts[1].strip())
            days = int(parts[2].strip())
        except:
            return "Severity and days must be numbers."

        parsed_symptoms.append({
            "name": name,
            "severity": severity,
            "days": days
        })

    if not parsed_symptoms:
        return "Please select at least one symptom."

    profile = {
        "age": age,
        "gender": gender,
        "symptoms": parsed_symptoms
    }

    # =================================================
    # MACHINE LEARNING MODE
    # =================================================
    if mode == "ml":

        results = predict_disease(profile)

        # Remove 0% diseases
        results = [(d, s) for d, s in results if s > 0]

        # Emergency detection (symptoms + predicted diseases)
        emergency_flag = check_emergency(profile, results)

        return render_template(
            "result.html",
            results=results,
            explanations={},   # ML has no explanation module yet
            emergency=emergency_flag,
            mode="Machine Learning"
        )

    # =================================================
    # RULE-BASED MODE
    # =================================================
    else:

        ranked = score_diseases(profile)

        normalized = normalize_scores(ranked)

        explanations = generate_explanations(profile)

        # Remove 0% diseases and limit to top 10
        top_results = [(d, s) for d, s in normalized if s > 0][:10]

        # Emergency detection
        emergency_flag = check_emergency(profile, top_results)

        return render_template(
            "result.html",
            results=top_results,
            explanations=explanations,
            emergency=emergency_flag,
            mode="Rule-Based"
        )


# -------------------------------------------------
# Run App
# -------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)