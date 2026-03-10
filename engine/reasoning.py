# New_Project/engine/reasoning.py

from data.loader import load_knowledge_base
import math

# Load knowledge base once
diseases, emergency_symptoms = load_knowledge_base()

# Cache rarity map for performance
rarity_map_global = None


# -------------------------------------------------
# Compute rarity factor (calculated once)
# -------------------------------------------------
def compute_symptom_rarity():
    global rarity_map_global

    if rarity_map_global is not None:
        return rarity_map_global

    symptom_count = {}
    total_diseases = len(diseases)

    for d in diseases:
        for s in d["symptoms"]:
            symptom_count[s] = symptom_count.get(s, 0) + 1

    rarity = {}
    for symptom, count in symptom_count.items():
        rarity[symptom] = math.log((total_diseases + 1) / (count + 1))

    rarity_map_global = rarity
    return rarity


# -------------------------------------------------
# Main scoring engine
# -------------------------------------------------
def score_diseases(profile):

    rarity_map = compute_symptom_rarity()
    scores = {}

    user_symptom_count = len(profile["symptoms"])

    # Dynamic minimum symptom match requirement
    if user_symptom_count >= 5:
        min_required_matches = 3
    elif user_symptom_count >= 3:
        min_required_matches = 2
    else:
        min_required_matches = 1

    for d in diseases:

        score = 0
        match_count = 0

        for s in profile["symptoms"]:
            if s["name"] in d["symptoms"]:
                weight = d["symptoms"][s["name"]]
                rarity = rarity_map.get(s["name"], 1)

                match_count += 1
                score += (weight * s["severity"] * s["days"]) * rarity

        # Skip diseases with insufficient symptom matches
        if match_count < min_required_matches:
            continue

        # ---------------- AGE SECTION (soft influence) ----------------
        if profile.get("age"):
            try:
                age = int(profile["age"])

                if age < 12:
                    score *= 1.05
                elif age > 60:
                    score *= 1.1
                else:
                    score *= 1.0
            except:
                pass

        # ---------------- GENDER SECTION (soft influence) ----------------
        if profile.get("gender"):
            gender = profile["gender"].lower()

            if gender in ["male", "female"]:
                score *= 1.02

        scores[d["name"]] = round(score, 2)

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    return ranked


# -------------------------------------------------
# Normalize scores to percentage
# -------------------------------------------------
def normalize_scores(ranked):

    if not ranked or ranked[0][1] == 0:
        return ranked

    max_score = ranked[0][1]

    normalized = []
    for disease, score in ranked:
        percent = round((score / max_score) * 100, 1)
        normalized.append((disease, percent))

    return normalized


# -------------------------------------------------
# Explanation generator
# -------------------------------------------------
def generate_explanations(profile):

    explanations = {}

    for d in diseases:
        matched = []

        for s in profile["symptoms"]:
            if s["name"] in d["symptoms"]:
                weight = d["symptoms"][s["name"]]
                contribution = weight * s["severity"] * s["days"]

                matched.append({
                    "symptom": s["name"],
                    "weight": weight,
                    "severity": s["severity"],
                    "days": s["days"],
                    "score": contribution
                })

        if matched:
            explanations[d["name"]] = matched

    return explanations


# -------------------------------------------------
# Emergency symptom / disease check
# -------------------------------------------------
def check_emergency(profile, results=None):

    # Symptom-based emergency check
    for s in profile["symptoms"]:
        if s["name"] in emergency_symptoms:
            return True

    # Disease-based emergency check
    if results:

        emergency_diseases = [
            "Heart attack",
            "Paralysis (brain hemorrhage)",
            "Hypertension"
        ]

        for disease, score in results:
            if disease in emergency_diseases and score >= 40:
                return True

    return False