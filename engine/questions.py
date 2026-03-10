questions = {
    "Dengue-Malaria": "Do you have chills or severe sweating?",
    "Heart Attack-GERD": "Does pain radiate to left arm or jaw?"
}

def get_question(top2):
    key = f"{top2[0]}-{top2[1]}"
    return questions.get(key, "Please provide more specific symptoms.")
