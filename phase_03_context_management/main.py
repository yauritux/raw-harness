from typing import Dict, List

import httpx

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "hermes3:latest"
MAX_MESSAGES_BEFORE_SUMMARY = 5 # TODO:// change this max messages implementation to max tokens

USER_QUERIES = [
    "Tell me a fact about LLM",
    "Tell me a fact about Context Engineering and its relation with LLM",
    "Tell me a fact about Harness Engineering and Loop Engineering",
    "Tell me a fact about Agent memory",
    "Tell me a fact about permissions in AI Agent",
    "Tell me how to verify AI Agent result",
]


def summarize_history(messages: List[Dict]) -> str:
    """Uses the LLM to summarize old context."""
    text_to_summarize = "\n".join([f"{m['role']}: {m['content']}" for m in messages])
    prompt = f"Summarize the following conversation history in 2 sentences:\n{text_to_summarize}"

    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
    }

    with httpx.Client(timeout=60.0) as client:
        return client.post(OLLAMA_URL, json=payload).json()["message"]["content"]


def chat(messages: List[Dict]) -> Dict:
    """Get response from LLM (Ollama)"""
    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": False,
    }

    with httpx.Client(timeout=60.0) as client:
        resp = client.post(OLLAMA_URL, json=payload)
        resp.raise_for_status()
        return resp.json()["message"]


def run_agent():
    # Start with a system summary placeholder
    messages = [{"role": "system", "content": "Summary of past events: None yet."}]

    for i in range(len(USER_QUERIES)):  # Simulate a long conversation
        messages.append({"role": "user", "content": f"{USER_QUERIES[i]}"})

        ai_response = chat(messages=messages)
        messages.append({"role": "assistant", "content": ai_response["content"]})

        print(f"\nConversation #{i+1}:")
        print(f"=" * (len(f"Conversation #{i+1}:")))
        print(messages)

        # Context management check
        if len(messages) > MAX_MESSAGES_BEFORE_SUMMARY:
            print(
                "\n[Context Manager] Window limit reached. Summarizing oldest turns..."
            )
            # Keep system prompt, summarize the rest
            summary = summarize_history(messages[1:-2])
            # Reset history with the new summary
            messages = [
                {"role": "system", "content": f"Summary of past events: {summary}"},
                messages[-2],  # Keep recent context
                messages[-1],
            ]
            print(f"[Context Manager] New context size: {len(messages)} messages")


if __name__ == "__main__":
    run_agent()
