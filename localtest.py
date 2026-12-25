from pathlib import Path
from ollama import chat
from google import genai

MODEL = "qwen3.5:4b"
MEMORY = Path(__file__).with_name("memory.txt")
RULES = """You are Jr, a personal assistant.
The person chatting with you is Andres. Call him "you".
Keep answers short. Say when you don't know."""

client = genai.Client()
gemini = client.chats.create(model="gemini-3.5-flash-lite")
history = []

while True:
    message = input("You: ")
    text = message.lower()
    if text == "bye":
        break
    if text.startswith("remember "):
        with MEMORY.open("a", encoding="utf-8") as file:
            file.write(message[9:] + "\n")
        print("Jr: Got it.")
        continue

    try:
        history.append({"role": "user", "content": message})
        if text.startswith("ask ") or text.startswith("hw "):
            question = message.split(" ", 1)[1]
            if text.startswith("hw "):
                question += "\n(Homework: give one hint or check my step. No final answer unless I ask.)"
            answer = gemini.send_message(question).text
            print("Gemini:", answer)
        else:
            facts = MEMORY.read_text(encoding="utf-8") if MEMORY.exists() else ""
            system = {"role": "system", "content": RULES + "\nNotes the user saved about himself:\n" + facts}
            answer = chat(model=MODEL, messages=[system] + history, think=False).message.content
            print("Jr:", answer)
        history.append({"role": "assistant", "content": answer})
    except Exception as error:
        print("Something went wrong:", error)