import time
from ollama import chat

start = time.perf_counter()

response = chat(
    model="qwen3.5:4b",
    messages=[
        {
            "role": "user",
            "content": "Explain what an API is in one short sentence."
        }
    ],
    think=False,
    options={
        "num_ctx": 8192,
        "num_predict": 100
    }
)

elapsed = time.perf_counter() - start

print("\nJUNIOR TEST:")
print(response.message.content)
print(f"\nTime: {elapsed:.2f} seconds")
print(f"Thinking: {getattr(response.message, 'thinking', None)}")