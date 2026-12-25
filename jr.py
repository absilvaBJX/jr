import config
from router import route
from pathlib import Path
import json
import urllib.request
from ollama import chat
from google import genai
from google.genai import types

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
        f"?latitude={config.LATITUDE}&longitude={config.LONGITUDE}"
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
history = []   # one history for both models
homework = False
mode = "auto"

def ask_gemini(question):
    global client
    if client is None:
        client = genai.Client()

    contents = []
    for turn in history:
        if turn["share"]:
            role = "model" if turn["role"] == "assistant" else "user"
            contents.append({"role": role, "parts": [{"text": turn["content"]}]})
    contents = contents[-config.MAX_HISTORY:]
    contents.append({"role": "user", "parts": [{"text": question}]})

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=contents,
        config=types.GenerateContentConfig(system_instruction=GEMINI_RULES),
    )
    return response.text

def ask_local(prompt):
    facts = MEMORY.read_text(encoding="utf-8") if MEMORY.exists() else ""
    system = {"role": "system", "content": RULES + "\nNotes the user saved about himself:\n" + facts}
    past = [{"role": t["role"], "content": t["content"]} for t in history[-config.MAX_HISTORY:]]
    response = chat(
        model=config.MODEL,
        messages=[system] + past + [{"role": "user", "content": prompt}],
        think=False,
        options={"num_ctx": config.CONTEXT_SIZE},
    )
    return response.message.content

print("Jr is ready. Commands: remember, notes, ask, hw, done, /local, /gemini, /auto, bye")

last_question = ""

while True:
    message = input("You: ")
    text = message.lower().strip()
    if not text:
        continue
    if text in ("/local", "/gemini", "/auto"):
        mode = text[1:]
        print(f"Jr: Mode is now {mode}.")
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
    if text == "think harder":
        if not last_question:
            print("Jr: Ask me something first.")
            continue
        message = "ask Think carefully and answer this: " + last_question

    try:
        target, question, homework, reason = route(message, homework, mode)

        if target == "weather":
            answer = get_weather()
            if reason == "greeting":
                answer = "Hey Andres! " + answer
            share = config.SHARE_LOCAL_CHAT
            print(f"Jr [{reason}]:", answer)
        elif target == "gemini":
            answer = ask_gemini(question)
            share = True
            print(f"Gemini [{reason}]:", answer)
        else:
            prompt = question
            share = config.SHARE_LOCAL_CHAT
            if target == "notes":
                share = False   # notes never go to Gemini
                notes = NOTES.read_text(encoding="utf-8")
                task = question[5:].lstrip(" :") if question.lower().startswith("notes") else question
                prompt = (
                    f"Here is the full text of the notes:\n<notes>\n{notes}\n</notes>\n\n"
                    f"Using the text above, answer: {task}\n"
                    "If the notes don't cover it, say so."
                )
            answer = ask_local(prompt)
            print(f"Jr [{reason}]:", answer)

        history.append({"role": "user", "content": message, "share": share})
        history.append({"role": "assistant", "content": answer, "share": share})
        if not message.startswith("ask Think carefully"):
            last_question = message
    except Exception as error:
        print("Something went wrong:", error)