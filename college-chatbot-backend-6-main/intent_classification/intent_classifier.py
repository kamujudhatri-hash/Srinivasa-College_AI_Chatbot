def classify_intent(question: str) -> str:
    text = question.lower().strip()

    exam_keywords = ["exam", "timetable", "schedule", "date sheet", "hall ticket", "results"]
    college_keywords = ["fee", "fees", "course", "branch", "attendance", "admission", "hostel"]
    out_of_domain_keywords = ["weather", "cricket", "movie", "recipe", "song", "football"]

    if any(k in text for k in out_of_domain_keywords):
        return "OUT_OF_DOMAIN"
    if any(k in text for k in exam_keywords):
        return "EXAM"
    if any(k in text for k in college_keywords):
        return "COLLEGE_INFO"

    return "GENERAL"