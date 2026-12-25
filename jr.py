from google import genai
from google.genai import types
from datetime import datetime
from pathlib import Path
import json
import urllib.request

# Amherst, MA. Change these if you're somewhere else.
LATITUDE = 42.39
LONGITUDE = -72.53

RULES = """
You are Jr, Andres's personal assistant.
Talk casually and keep answers short and clear.
Andres is a first-year Electrical Engineering student.

For homework: give one hint or step at a time and check his work.
Only give the full solution if he asks for it.

You can't see his calendar. You can only see notes that are pasted into the message.
Only talk about weather using data given to you. Never make it up.
"""

def get_weather():
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={LATITUDE}&longitude={LONGITUDE}"
        "&current=temperature_2m"
        "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
        "&temperature_unit=fahrenheit&timezone=America/New_York&forecast_days=1"
    )
    with urllib.request.urlopen(url, timeout=10) as reply:
        data = json.load(reply)
    today = data["daily"]
    return (
        f"Now {data['current']['temperature_2m']}F, "
        f"high {today['temperature_2m_max'][0]}F, "
        f"low {today['temperature_2m_min'][0]}F, "
        f"chance of rain or snow {today['precipitation_probability_max'][0]}%"
    )

client = genai.Client()
chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config=types.GenerateContentConfig(system_instruction=RULES),
)

print("Jr is ready. Type 'bye' to quit.")

while True:
    message = input("You: ")
    if message.lower() == "bye":
        break
    try:
        text = message.lower()
        if text.startswith("notes"):
            notes = Path(__file__).with_name("notes.txt").read_text(encoding="utf-8")
            message += f"\nUse these notes, and tell me if they don't cover it:\n{notes}"
        if text.startswith("good morning") or "weather" in text:
            date = datetime.now().strftime("%A, %B %d")
            message += f"\n(Date: {date}. Today's weather: {get_weather()})"
            if text.startswith("good morning"):
                message += " Give me a short briefing."
        response = chat.send_message(message)
        print("Jr:", response.text)
    except Exception as error:
        print("Something went wrong:", error)