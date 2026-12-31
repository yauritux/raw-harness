# raw-harness

A tutorial on **harness engineering**, built from scratch in Python with **no agent framework**.

A large language model on its own only turns text into text. The *harness* is the code around it that turns those calls into something useful. This project builds that code one phase at a time, so you can see what frameworks usually hide from you.

The LLM runs locally through [Ollama](https://ollama.com), so you can follow along without an API key or a paid subscription.

## Who this is for

Anyone who wants to learn harness engineering from the low level up. You should be comfortable reading basic Python and using a terminal.

## Principles

- **No frameworks or LLM SDKs.** We talk to Ollama's REST API directly over HTTP.
- **Free to run.** The model runs on your own machine.
- **One concept per phase.** Each phase lives in its own folder with its own notes and runnable code.

## Phases

| Phase | Folder | What you learn |
|-------|--------|----------------|
| 1. The Raw Client | [`phase_01_raw_client/`](phase_01_raw_client/) | Calling the model over HTTP, the `messages` array, and why "memory" is just resending the history |
| 2. The Agent Loop | [`phase_02_agent_loop/`](phase_02_agent_loop/) | Describing tools with JSON schemas, running the tool the model asks for, and looping until it gives a final answer |
| 3. Context Management | [`phase-03-context-management/`](phase-03-context-management/) | Keeping the history bounded by summarizing older messages |

## Prerequisites

- [Python](https://www.python.org/) 3.13 or newer
- [uv](https://docs.astral.sh/uv/) for managing the environment and dependencies
- [Ollama](https://ollama.com/download), installed and running
- About 5 GB of free disk space for the model

## Quickstart

1. Download the model:

   ```bash
   ollama pull hermes3
   ```

2. Make sure Ollama is running. The desktop app starts it for you. Otherwise, run this in a separate terminal:

   ```bash
   ollama serve
   ```

3. From the project root, install the dependencies:

   ```bash
   uv sync
   ```

4. Run a phase:

   ```bash
   uv run phase_01_raw_client/main.py
   uv run phase_02_agent_loop/main.py
   uv run phase-03-context-management/main.py
   ```

Phase 1 asks for the capital of Indonesia, then asks a follow-up about "that city". Phase 2 asks about the weather in Jakarta, which the model answers by calling a tool. Phase 3 asks six questions in a row and prints the history as it grows and gets compressed; it makes several model calls, so it takes longer. The model's wording will differ from run to run.

## How Phase 1 works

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

## How Phase 2 works

A model can't check the weather, but it can *ask the harness* to do it. Each request now includes a `tools` list that describes what is available:

```json
{
  "type": "function",
  "function": {
    "name": "get_current_weather",
    "description": "Get the current weather for a specific city",
    "parameters": {
      "type": "object",
      "properties": {
        "city": {"type": "string", "description": "The city name"}
      },
      "required": ["city"]
    }
  }
}
```

If the model wants a tool, its reply contains `tool_calls` with the tool name and arguments. **The model doesn't run anything.** The harness runs the function, appends both the model's request and a `tool` message with the result, and calls the model again. A reply without `tool_calls` is the final answer, and the loop ends.

```mermaid
sequenceDiagram
    participant H as Harness (main.py)
    participant O as Ollama
    participant T as mock_weather_tool
    H->>O: [user] + tools
    O-->>H: tool_calls: get_current_weather(city)
    H->>T: run with city
    T-->>H: result
    H->>O: [user, assistant tool_calls, tool result] + tools
    O-->>H: final answer
```

The weather tool is a mock that always reports 30°C and sunny, so no weather API is needed.

To keep the loop easy to read, this sample leaves some things out:

- It runs only the first tool call in a reply.
- It always calls the weather function, without checking which tool was requested.
- It has no limit on the number of iterations.
- It doesn't check for HTTP errors or invalid arguments.

## How Phase 3 works

Phase 1 showed that the harness resends the whole history on every request. That history keeps growing, and a model can only read so much at once (its **context window**). Phase 3 keeps the history short by replacing older messages with a summary.

After each reply, if there are more than `MAX_MESSAGES_BEFORE_SUMMARY` (5) messages, the harness:

1. Takes everything except the system message and the latest question and answer.
2. Asks the model, in a separate request, to summarize it in two sentences.
3. Rebuilds the history as the summary (in the system message), the latest question and the latest answer.

```mermaid
flowchart TD
    A[Add the question] --> B[Call the model and add the reply]
    B --> C{More than 5 messages?}
    C -- No --> D[Next question]
    C -- Yes --> E[Summarize the older messages]
    E --> F[New history: summary + last question and answer]
    F --> D
```

With the six sample questions, this happens after the third and fifth answers.

This is a deliberately simple version, with limits worth knowing:

- **Earlier summaries are lost.** The system message, which holds the previous summary, is left out of the text being summarized. The second compression therefore forgets what the first one saved.
- It counts messages, not tokens, so a few very long messages can still overflow the context window.
- A two-sentence summary drops most of the detail.
- The summary takes the place of the system message, so there is no room for other instructions.

## Things to try

- Remove the line that appends the assistant's reply to `history`, then run it again and compare the follow-up answer.
- Change the `system` message and see how the tone changes.
- Set `MODEL` in `main.py` to another model you have pulled. `ollama list` shows them. Phase 2 needs a model that supports tool calling.
- In Phase 2, add a second tool and dispatch on the tool name.
- In Phase 2, ask something that needs no tool and see whether the model still calls one.
- In Phase 2, add a maximum number of iterations to the loop.
- In Phase 3, include the previous summary in the text being summarized, then compare the summary after the fifth answer.
- In Phase 3, change `MAX_MESSAGES_BEFORE_SUMMARY` and see how often compression happens.
- In Phase 3, ask a final question about the first topic and see whether the model still remembers it.

## Troubleshooting

| Symptom | Likely cause and fix |
|---------|----------------------|
| `httpx.ConnectError` | Ollama isn't running. Start the app or run `ollama serve`. |
| `404 Not Found` from `/api/chat` in Phase 1 or 3 | The model hasn't been downloaded. Run `ollama pull hermes3`. |
| `KeyError: 'message'` in Phase 2 | Ollama returned an error instead of a reply, for example because the model is missing. Print `resp` to see the message. |
| `httpx.ReadTimeout` | The reply took longer than 60 seconds, which can happen while the model first loads. Run it again, raise the `timeout` in `main.py`, or use a smaller model. |

## Project layout

```
raw-harness/
├── phase_01_raw_client/
│   ├── README.md      # notes for this phase
│   └── main.py        # raw HTTP client for Ollama
├── phase_02_agent_loop/
│   ├── README.md      # notes for this phase
│   └── main.py        # tool-calling loop
├── phase-03-context-management/
│   ├── README.md      # notes for this phase
│   └── main.py        # history summarization
├── pyproject.toml     # project metadata and dependencies
├── uv.lock            # pinned dependency versions
└── .python-version    # Python 3.13
```

## Dependencies

All three phases only need [`httpx`](https://www.python-httpx.org/). `pyproject.toml` also lists `jsonschema` and `pyyaml`, which no code uses yet, and the formatters `black` and `isort`:

```bash
uv run isort .
uv run black .
```
