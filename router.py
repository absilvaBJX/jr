import re
from ollama import chat
import config

PROMPT = """Classify the user's message into exactly ONE category.

Categories:
greeting, weather, notes, check, homework, hard, chat

Definitions:
greeting: Hello, good morning, good afternoon, good night, goodbye.
weather: Weather, temperature, forecasts, or weather-based clothing.
notes: Questions about saved personal notes.
check: Requests for a second opinion, verification, or double-checking.
homework: School exercises in math, physics, circuits, or engineering.
hard: Programming, coding, or detailed technical explanations.
chat: Ordinary conversation, thanks, and simple questions.

Return only one category name.
"""

def decide(message):
    text = message.lower().strip()

    # Ordinary conversational questions
    if re.search(
        r"\b(how are you|how's it going|how is it going|how are things)\b",
        text
    ):
        return "chat"

    # Thanks should be normal conversation
    if re.search(
        r"\b(thank you|thanks|thank|thx)\b",
        text
    ):
        return "chat"

    # Obvious greetings
    if re.fullmatch(
        r"(hi|hey|hello|good morning|good afternoon|"
        r"good evening|good night|bye|goodbye)[!. ]*",
        text
    ):
        return "greeting"

    # Programming requests
    if re.search(
        r"\b(code|coding|program|programming|python|javascript)\b",
        text
    ):
        return "hard"

    # Explicit checking requests
    if re.search(
        r"\b(double check|check my answer|verify my answer|"
        r"second opinion|think harder)\b",
        text
    ):
        return "check"

    reply = chat(
        model=config.MODEL,
        messages=[
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": message},
        ],
        think=False,
        options={
            "temperature": 0,
            "num_ctx": config.CONTEXT_SIZE,
        },
    ).message.content.lower().strip()

    found = re.search(
        r"\b(greeting|weather|notes|check|homework|hard|chat)\b",
        reply
    )

    return found.group(1) if found else "chat"