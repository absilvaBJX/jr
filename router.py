import re
from ollama import chat
import config

PROMPT = """You are the routing part of JUNIOR, a personal AI assistant.
Read the user's whole message and choose exactly ONE label based on its meaning.

smalltalk: only a greeting, thanks or casual talk, with no question or task
self: asks who or what JUNIOR is, or what it can do
weather: asks about the forecast, temperature or what to wear
notes: asks about what is in the saved notes
memory: asks what JUNIOR remembers about the user
save_memory: explicitly asks JUNIOR to remember something about the user
save_note: explicitly asks to add something to the notes
suggest_memory: states a lasting, non-sensitive preference without asking to save it
check: wants something double checked, verified or sent to a smarter AI
homework: wants help with a school exercise
hard: coding or a task needing a lot of technical reasoning
chat: any other question or request

Return only the label."""

LABELS = (r"\b(smalltalk|self|weather|notes|memory|save_memory|save_note|"
          r"suggest_memory|check|homework|hard|chat)\b")

def decide(message):
    try:
        response = chat(
            model=config.MODEL,
            messages=[{"role": "system", "content": PROMPT},
                      {"role": "user", "content": message}],
            think=False,
            options={"temperature": 0, "num_ctx": config.CONTEXT_SIZE, "num_predict": 24},
        )
        match = re.search(LABELS, response.message.content.lower())
        if match:
            return match.group(1)
    except Exception as error:
        print("Router problem:", error)
    return "smalltalk"   # if unsure because of an error, stay local