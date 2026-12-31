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
| 4. Tools & Validation | [`phase_04_tools/`](phase_04_tools/) | Registering tools and validating the model's arguments against a JSON schema before running them |
| 5. Memory | [`phase_05_memory/`](phase_05_memory/) | Saving facts to a file with a tool, and loading them into the system prompt in later sessions |
| 6. Permissions | [`phase_06_permissions/`](phase_06_permissions/) | Checking each tool call against a policy, and asking a human before destructive actions |
| 7. Verification | [`phase_07_verification/`](phase_07_verification/) | Scoring the model's tool calls against expected results with an eval harness |

Each folder's README explains how that phase works and suggests things to try.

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
   uv run phase_04_tools/main.py
   uv run phase_05_memory/main.py
   uv run phase_06_permissions/main.py
   uv run phase_07_verification/main.py
   ```

Phase 1 asks for the capital of Indonesia, then asks a follow-up about "that city". Phase 2 asks about the weather in Jakarta, which the model answers by calling a tool. Phase 3 asks six questions in a row and prints the history as it grows and gets compressed; it makes several model calls, so it takes longer. Phase 4 asks for a BMI using words instead of numbers, and the tool arguments are rejected. Phase 5 saves a fact to `agent_memory.json`, then answers a question about it with a fresh history. Phase 6 asks to delete a file and waits for you to type `y` or `n`; the tool is a mock, so nothing is deleted. Phase 7 runs two test cases and prints an eval score. The model's wording will differ from run to run.

## Troubleshooting

| Symptom | Likely cause and fix |
|---------|----------------------|
| `httpx.ConnectError` | Ollama isn't running. Start the app or run `ollama serve`. |
| `404 Not Found` from `/api/chat` in Phase 1, 3 or 7 | The model hasn't been downloaded. Run `ollama pull hermes3`. |
| `KeyError: 'message'` in Phase 2, 4, 5 or 6 | Ollama returned an error instead of a reply, for example because the model is missing. Print `resp` to see the message. |
| Phase 4 or 6 prints nothing | The model answered in text instead of calling the tool, and the script doesn't print that. Run it again. |
| `httpx.ReadTimeout` | The reply took longer than 60 seconds, which can happen while the model first loads. Run it again, raise the `timeout` in `main.py`, or use a smaller model. |

## Project layout

```
raw-harness/
├── phase_01_raw_client/
│   ├── README.md      # how this phase works
│   └── main.py        # raw HTTP client for Ollama
├── phase_02_agent_loop/
│   ├── README.md      # how this phase works
│   └── main.py        # tool-calling loop
├── phase-03-context-management/
│   ├── README.md      # how this phase works
│   └── main.py        # history summarization
├── phase_04_tools/
│   ├── README.md      # how this phase works
│   └── main.py        # tool registry and argument validation
├── phase_05_memory/
│   ├── README.md      # how this phase works
│   └── main.py        # long-term memory in a JSON file
├── phase_06_permissions/
│   ├── README.md      # how this phase works
│   └── main.py        # policy checks and human approval
├── phase_07_verification/
│   ├── README.md      # how this phase works
│   └── main.py        # eval harness for tool calls
├── pyproject.toml     # project metadata and dependencies
├── uv.lock            # pinned dependency versions
└── .python-version    # Python 3.13
```

## Dependencies

All phases use [`httpx`](https://www.python-httpx.org/), and Phase 4 adds [`jsonschema`](https://python-jsonschema.readthedocs.io/). `pyproject.toml` also lists `pyyaml`, which no code uses yet, and the formatters `black` and `isort`:

```bash
uv run isort .
uv run black .
```
