import json
from typing import Dict, List

import httpx

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "hermes3:latest"


def chat(messages: List[Dict]) -> Dict:
    """Raw HTTP POST to Ollama."""
    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": False,
    }

    with httpx.Client(timeout=60.0) as client:
        response = client.post(OLLAMA_URL, json=payload)
        response.raise_for_status()
        return response.json()


def main():
    # The model has no memory (stateless). We must provide the entire history (a.k.a. Scratchpad).
    history = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "What is the capital of Indonesia?"},
    ]

    print("Sending request to Ollama...")
    print(f"Prompt: {history}")
    response = chat(history)

    # Extract the assistant's reply (this is the response from our local LLM, Ollama)
    ai_response = response["message"]["content"]
    print(f"AI (Hermes): {ai_response}\n")

    # To continue the conversation, we append the response to history
    history.append({"role": "assistant", "content": ai_response})
    history.append({"role": "user", "content": "What is the population of that city?"})

    print("\nSending follow-up (resending full history)...")
    print(f"Prompt: {history}")
    response = chat(history)
    print(f"AI (Hermes): {response['message']['content']}")


if __name__ == "__main__":
    main()
