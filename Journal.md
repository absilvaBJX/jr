12/24/26 - Day 1
Did: Installed Python and VS Code. Connected Gemini and got my first reply. Gave Jr its name and homework rules. Added a weather briefing and a notes file it can read. Put the project on GitHub. Installed Ollama to run a local Jr and gave it a memory file.

Benchmarks (ThinkPad T14, one test): qwen3.5 2b got 7.45 tokens/s and 4b got 7.50 tokens/s. Chose 4b for the laptop. Home PC not tested yet.

Learned: What loops, functions and API keys are.

Problems: Weather only worked after "good morning", so I changed the code to also check for "weather". Local 2b got confused about who I was when it remembered that I like homework hints. I fixed it by telling it I'm Andres. It still gave a full answer instead of a hint.Bug: 'client has been closed' when asking Gemini. Fix: saved the client in its own variable so it stays open. Local model gave a wrong circuit answer and a garbled briefing. Moved homework to Gemini and made code print the weather.

Next: Connect local Jr to Gemini.

12/25/26 - Day 2
Did: Moved routing into router.py. Added /local, /gemini and /auto modes. Added one shared history for local Jr and Gemini. By default, notes and local chat stay off Gemini.

Problems: route() got 3 arguments but only took 2 because router.py was the old version. Fixed some indentation mistakes and two lines stuck together.

Learned: Python uses indentation to group lines, and I need to save and restart after changing files.

Next: Update the README, then pick the next feature.