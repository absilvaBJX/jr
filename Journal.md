12/24/26 - Day 1
Did: Installed Python and VS Code. Connected Gemini and got my first reply. Gave Jr its name and homework rules. Added a weather briefing and a notes file it can read. Put the project on GitHub. Installed Ollama to run a local Jr and gave it a memory file.

Benchmarks (ThinkPad T14, one test): qwen3.5 2b got 7.45 tokens/s and 4b got 7.50 tokens/s. Chose 4b for the laptop. Home PC not tested yet.

Learned: What loops, functions and API keys are.

Problems: Weather only worked after "good morning", so I changed the code to also check for "weather". Local 2b got confused about who I was when it remembered that I like homework hints. I fixed it by telling it I'm Andres. It still gave a full answer instead of a hint.Bug: 'client has been closed' when asking Gemini. Fix: saved the client in its own variable so it stays open. Local model gave a wrong circuit answer and a garbled briefing. Moved homework to Gemini and made code print the weather.

Next: Connect local Jr to Gemini.