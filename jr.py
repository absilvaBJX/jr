from pathlib import Path
import json
import re
import urllib.request
from ollama import chat
from google import genai
from google.genai import types
import config
from router import decide

FOLDER = Path(__file__).parent
MEMORY = FOLDER / "memory.txt"
NOTES = FOLDER / "notes.txt"

RULES = f"""You are JUNIOR, a personal AI assistant that Andres built.
You are his representative. You run on his computer using the {config.MODEL} model through Ollama.
You handle small talk and his saved info. Gemini, a separate AI, does the heavy lifting.
Keep answers short. Say when you don't know.
Never claim to be doing something you aren't.
Reply in English unless Andres writes in another language."""

GEMINI_RULES = """Keep answers under 5 sentences unless asked for more."""

client = None
history = []

def get_weather():
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={config.LATITUDE}&longitude={config.LONGITUDE}"
        "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
        "&temperature_unit=fahrenheit&timezone=America/New_York&forecast_days=1"
    )
    with urllib.request.urlopen(url, timeout=10) as reply:
        today = json.load(reply)["daily"]
    return (f"High {today['temperature_2m_max'][0]}F, low {today['temperature_2m_min'][0]}F, "
            f"{today['precipitation_probability_max'][0]}% chance of rain or snow.")

def ask_gemini(question):
    global client
    if client is None:
        client = genai.Client()
    contents = [{"role": "model" if t["role"] == "assistant" else "user",
                 "parts": [{"text": t["content"]}]}
                for t in history if t["share"]][-config.MAX_HISTORY:]
    contents.append({"role": "user", "parts": [{"text": question}]})
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=contents,
        config=types.GenerateContentConfig(system_instruction=GEMINI_RULES),
    )
    return response.text

def ask_local(prompt):
    facts = MEMORY.read_text(encoding="utf-8") if MEMORY.exists() else ""
    system = {"role": "system", "content": RULES + "\nSaved facts about Andres:\n" + facts}
    past = [{"role": t["role"], "content": t["content"]} for t in history[-config.MAX_HISTORY:]]
    response = chat(
        model=config.MODEL,
        messages=[system] + past + [{"role": "user", "content": prompt}],
        think=False,
        options={"num_ctx": config.CONTEXT_SIZE},
    )
    return response.message.content

def extract(message, pattern):
    match = re.match(pattern, message.strip(), flags=re.IGNORECASE)
    return match.group(1).strip() if match else None

def save(path, content):
    private = r"\b(password|api key|social security|bank account|diagnosis|medication|religion|home address)\b"
    if re.search(private, content, flags=re.IGNORECASE):
        print("JUNIOR: I won't save sensitive information.")
        return
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    gap = "\n" if old and not old.endswith("\n") else ""
    with path.open("a", encoding="utf-8") as file:
        file.write(gap + content + "\n")
    print(f"JUNIOR: Saved to {path.name}.")

mode = "auto"
pending_memory = None
last_question = ""
last_answer = ""
last_can_check = False

print("JUNIOR is ready. Controls: remember, /local, /gemini, /auto, bye")

while True:
    message = input("You: ")
    text = message.lower().strip()

    if not text:
        continue
    if text == "bye":
        break
    if text in ("/local", "/gemini", "/auto"):
        mode = text[1:]
        print(f"JUNIOR: Mode is now {mode}.")
        continue

    if pending_memory:
        content, pending_memory = pending_memory, None
        if re.fullmatch(r"(yes|ye|ya|yea|yeah|yep|sure|ok|okay)[.! ]*", text):
            save(MEMORY, content)
            continue
        if re.fullmatch(r"(no|nope|nah)[.! ]*", text):
            print("JUNIOR: Okay, I won't save it.")
            continue

    try:
        fact = extract(message, r"(?:please )?remember (?:that )?(.+)")
        if fact and not text.endswith("?"):
            save(MEMORY, fact)
            continue

        label = decide(message)
        print(f"(JUNIOR decided: {label})")

        if label == "save_note":
            note = extract(message, r".*?\b(?:add|save)\b(?: to (?:my )?notes(?: that)?)? (.+?)(?: to (?:my )?notes)?$")
            if note:
                save(NOTES, note)
            else:
                print("JUNIOR: What should I add to your notes?")
            continue
        if label == "save_memory":
            print("JUNIOR: Start with 'remember that' and tell me what to save.")
            continue
        if label == "suggest_memory":
            pending_memory = message.strip()
            print("JUNIOR: Want me to remember that?")
            continue

        share = config.SHARE_LOCAL_CHAT
        stays_local = label in ("weather", "notes", "memory", "self")
        use_gemini = not stays_local and (
            mode == "gemini"
            or (mode == "auto" and config.ALLOW_CLOUD_ROUTING
                and label != "smalltalk")
        )

        if label == "weather":
            answer = get_weather()
        elif label == "notes":
            share = False
            notes = NOTES.read_text(encoding="utf-8") if NOTES.exists() else "No notes yet."
            answer = ask_local(f"<notes>\n{notes}\n</notes>\n\nUsing these notes, answer: {message}\n"
                               "If they don't cover it, say so.")
        elif use_gemini:
            question = message
            if label == "check" and last_question and last_can_check:
                question = (f"{message}\n\nPrevious question: {last_question}\n"
                            f"Previous answer: {last_answer}\nCheck it and fix any mistakes.")
            print("JUNIOR: Let me ask Gemini.")
            answer = ask_gemini(question)
            share = True
        else:
            if label == "memory":
                share = False
            answer = ask_local(message)

        print("Gemini:" if use_gemini else "JUNIOR:", answer)
        history.append({"role": "user", "content": message, "share": share})
        history.append({"role": "assistant", "content": answer, "share": share})
        if label != "check":
            last_question, last_answer = message, answer
            last_can_check = label not in ("notes", "memory")
    except Exception as error:
        print("Something went wrong:", error)