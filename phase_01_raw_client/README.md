# Phase 1: The Raw Client

The LLM is a stateless text-in, text-out HTTP API. In this phase, we bypass all SDKs and interact directly with Ollama's REST API. We learn how to format the `messages` array, handle the JSON response, and understand that "memory" is just us resending the history (a.k.a. **Scratchpad**).

## Run it

From the project root, after the [setup steps](../README.md#quickstart):

```bash
uv run phase_01_raw_client/main.py
```

## How it works

The whole client is one `POST` to `http://localhost:11434/api/chat`:

```json
{
  "model": "hermes3:latest",
  "messages": [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "What is the capital of Indonesia?"}
  ],
  "stream": false
}
```

The reply text is in `response["message"]["content"]`.

The API is **stateless**: the model remembers nothing between requests. To ask a follow-up, the harness appends the reply and the new question to the list, then sends all of it again:

```mermaid
sequenceDiagram
    participant H as Harness (main.py)
    participant O as Ollama
    H->>O: [system, user]
    O-->>H: assistant reply
    Note over H: append the reply and the next question
    H->>O: [system, user, assistant, user]
    O-->>H: assistant reply
```

That is why the model knows "that city" means Jakarta.

## Things to try

- Remove the line that appends the assistant's reply to `history`, then run it again and compare the follow-up answer.
- Change the `system` message and see how the tone changes.
- Set `MODEL` in `main.py` to another model you have pulled. `ollama list` shows them.
