import json
import os

import httpx

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "hermes3:latest"
MEMORY_FILE = "agent_memory.json"


def load_memory() -> str:
    if not os.path.exists(MEMORY_FILE):
        return "No long-term memories."

    with open(MEMORY_FILE, "r") as f:
        memories = json.load(f)

    return "\n".join([f"- {m}" for m in memories])


def save_memory(fact: str):
    memories = []
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            memories = json.load(f)

    if fact in memories:
        return "Already in memory."
    memories.append(fact)
    with open(MEMORY_FILE, "w") as f:
        json.dump(memories, f)
    return "Memory saved."


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "save_memory",
            "description": "Save a NEW fact to long-term memory. Use only when the user explicitly asks you to remember something. Never use it to answer a question.",
            "parameters": {
                "type": "object",
                "properties": {
                    "fact": {
                        "type": "string",
                        "description": "The fact to remember, as a full sentence",
                    }
                },
                "required": ["fact"],
            },
        },
    }
]


def run_agent(prompt: str, max_steps: int = 3):
    system = (
        "You are an assistant. Answer questions directly from your long-term memories. "
        "Call save_memory only when the user asks you to remember something new.\n"
        f"Your long-term memories:\n{load_memory()}"
    )
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": prompt},
    ]

    with httpx.Client(timeout=60.0) as client:
        for step in range(max_steps):
            payload = {"model": MODEL, "messages": messages, "stream": False}
            if step == 0 and "remember" in prompt.lower():
                payload["tools"] = (
                    TOOLS  # offered only on the first step of a "remember" request
                )

            msg = client.post(OLLAMA_URL, json=payload).json()["message"]
            messages.append(msg)

            if not msg.get("tool_calls"):
                print(f"[Agent] {msg['content']}")
                return

            for call in msg["tool_calls"]:
                fact = call["function"]["arguments"].get("fact")
                if isinstance(fact, str) and fact.strip():
                    print(f"[Agent] Saving: {fact}")
                    result = save_memory(fact)
                else:
                    result = "Error: missing 'fact'. If the user asked a question, answer it in plain text."
                print(f"[System] {result}")
                messages.append({"role": "tool", "content": result})


if __name__ == "__main__":
    # Run 1: Save a memory
    run_agent("Remember that the user's favorite IoT protocol is MQTT.")

    # Run 2: Ask about it (restarts the script, proving persistence)
    print("\n--- Restarting Agent ---")
    run_agent("What is my favorite IoT protocol?")
