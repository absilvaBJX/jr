def route(message, homework):
    """Decides where a message goes. It doesn't call any AI."""
    text = message.lower()

    if text.startswith("good morning") or (not homework and "weather" in text):
        return "weather", message, homework, "weather"

    if text.startswith("hw "):
        homework = True

    if text.startswith("ask "):
        return "gemini", message.split(" ", 1)[1], homework, "ask"

    if homework and not text.startswith("notes"):
        question = message
        if text.startswith("hw "):
            question = message.split(" ", 1)[1]
        return "gemini", "HOMEWORK: " + question, homework, "homework"

    if text.startswith("notes"):
        return "notes", message, homework, "notes"

    return "local", message, homework, "chat"