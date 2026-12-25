import config
from router import route
from pathlib import Path
import json
import urllib.request
from ollama import chat
from google import genai
from google.genai import types

MODEL = config.MODEL
LATITUDE = config.LATITUDE
LONGITUDE = config.LONGITUDE
FOLDER = Path(__file__).parent
MEMORY = FOLDER / "memory.txt"
NOTES = FOLDER / "notes.txt"

RULES = """You are Jr, a personal assistant.
The person chatting with you is Andres. Call him "you".
Keep answers short. Say when you don't know."""

GEMINI_RULES = """Keep answers under 5 sentences unless asked for more.
If a message starts with HOMEWORK:, give one hint or check the step.
Give the full answer only when the student asks for it."""

def get_weather():
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={LATITUDE}&longitude={LONGITUDE}"
        "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
        "&temperature_unit=fahrenheit&timezone=America/New_York&forecast_days=1"
    )
    with urllib.request.urlopen(url, timeout=10) as reply:
        today = json.load(reply)["daily"]
    return (
        f"High {today['temperature_2m_max'][0]}F, "
        f"low {today['temperature_2m_min'][0]}F, "
        f"{today['precipitation_probability_max'][0]}% chance of rain or snow."
    )

client = None
gemini = None

def get_gemini():
    global client, gemini

    if client is None:
        client = genai.Client()

    if gemini is None:
        gemini = client.chats.create(
            model="gemini-3.5-flash-lite",
            config=types.GenerateContentConfig(
                system_instruction=GEMINI_RULES
            ),
        )

    return gemini
history = []
homework = False

print("Jr is ready. Commands: remember, notes, ask, hw, done, bye")

while True:
    message = input("You: ")
    text = message.lower()
    if not text.strip():
        continue
    if text == "bye":
        break
    if text == "done":
        homework = False
        print("Jr: Homework mode off.")
        continue
    if text.startswith("remember "):
        with MEMORY.open("a", encoding="utf-8") as file:
            file.write(message[9:] + "\n")
        print("Jr: Got it.")
        continue

    try:
        target, question, homework, reason = route(message, homework)

        if target == "weather":
            label = "Jr: Good morning, Andres!" if text.startswith("good morning") else "Jr:"
            print(label, get_weather())
            continue

        if target == "gemini":
            answer = get_gemini().send_message(question).text
            print("Gemini:", answer)
        else:
            prompt = question
            if target == "notes":
                notes = NOTES.read_text(encoding="utf-8")
                task = question[5:].lstrip(" :")
                prompt = (
                    f"Here is the full text of the notes:\n<notes>\n{notes}\n</notes>\n\n"
                    f"Using the text above, answer: {task}\n"
                    "If the notes don't cover it, say so."
                )
            facts = MEMORY.read_text(encoding="utf-8") if MEMORY.exists() else ""
            system = {"role": "system", "content": RULES + "\nNotes the user saved about himself:\n" + facts}
            messages = [system] + history[-config.MAX_HISTORY:] + [{"role": "user", "content": prompt}]
            answer = chat(
                model=MODEL,
                messages=messages,
                think=False,
                options={"num_ctx": config.CONTEXT_SIZE},
            ).message.content
            print("Jr:", answer)

        history.append({"role": "user", "content": message})
        history.append({"role": "assistant", "content": answer})
    except Exception as error:
        print("Something went wrong:", error)