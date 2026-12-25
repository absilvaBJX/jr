import re

GREETING = r"(hi|hey|hello|yo|sup|what'?s up|good (morning|afternoon|evening))( (jr|junior))?[\s!.,?]*"
NOTES = r"^notes\b|\b(my|the) notes\b"
HOMEWORK = (r"\b(homework|solve|calculate|derivative|integral|check my (answer|work))\b"
            r"|\bi got -?\d"
            r"|\d[\s-]*(v|volts?|ohms?|ω|amps?|ma|watts?|hz|kg|newtons?|m/s)(?![a-z])")
HARD = r"\b(explain why|step by step|compare|debug|my code)\b"

def route(message, homework, mode):
    """Decides where a message goes. It doesn't call any AI."""
    text = message.lower().strip()

    if re.fullmatch(GREETING, text):
        return "weather", message, homework, "greeting"
    if not homework and "weather" in text:
        return "weather", message, homework, "weather"
    if text.startswith("ask "):
        return "gemini", message.split(" ", 1)[1], homework, "ask"
    if re.search(NOTES, text):
        return "notes", message, homework, "notes"

    if text.startswith("hw ") or re.search(HOMEWORK, text):
        homework = True
    task = message[3:] if text.startswith("hw ") else message

    if mode == "local":
        if homework:
            task += "\n(Give one hint. No final answer unless I ask.)"
        return "local", task, homework, "forced local"
    if homework:
        return "gemini", "HOMEWORK: " + task, homework, "homework"
    if mode == "gemini":
        return "gemini", task, homework, "forced gemini"
    if re.search(HARD, text) or len(text.split()) > 60:
        return "gemini", task, homework, "harder question"
    return "local", task, homework, "chat"