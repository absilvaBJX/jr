# Jr

Jr is my project to automate something I did every time I used AI: switching between different AIs for different tasks. I wanted one place to ask for anything my own way, and it seemed like a nice project for winter break.

## What it does now
- Chats with a local model (Qwen) or Google's Gemini
- Picks a route automatically, or I choose with /local, /gemini and /auto
- Gives homework hints, weather and answers from my notes
- Remembers facts I tell it to

## How to run it
Install Ollama and run `ollama pull qwen3.5:4b`. Then run `pip install google-genai ollama`, set GEMINI_API_KEY and run `jr.py`.

## Next
- Add Claude and GPT, with a daily spending limit
- Move it to my home PC and add voice