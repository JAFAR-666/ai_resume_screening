SKILLS = ["python","java","sql","ml","aws","docker","flask"]

def extract_skills(text):
    return [s for s in SKILLS if s in text]
