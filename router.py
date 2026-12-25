def route(message, homework, mode):
    """Decides where a message goes. It doesn't call any AI."""
    text = message.lower()

    if text.startswith("good morning") or (not homework and "weather" in text):
        return "weather", message, homework, "weather"

    if text.startswith("hw "):
        homework = True

    if text.startswith("ask "):
        return "gemini", message.split(" ", 1)[1], homework, "ask"

    if text.startswith("notes"):
        return "notes", message, homework, "notes"

    task = message[3:] if text.startswith("hw ") else message

    if mode == "local":
        if homework:
            task += "\n(Give one hint. No final answer unless I ask.)"
        return "local", task, homework, "forced local"

    if homework:
        return "gemini", "HOMEWORK: " + task, homework, "homework"

    if mode == "gemini":
        return "gemini", task, homework, "forced gemini"

    return "local", task, homework, "chat"