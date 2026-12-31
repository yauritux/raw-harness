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

## Foundations of harness engineering

A useful way to think about an AI agent is:

> **Agent = Model + Harness**

The model proposes what to do next. The harness decides what the model sees, carries out what it asks for, and checks the result. **Harness engineering** is the work of designing that surrounding code so the agent is useful, reliable and safe.

The model has three limits that the harness has to make up for:

- **It only produces text.** It can't read a file or call an API by itself.
- **It is stateless.** It remembers nothing between requests, and each request can only hold so much.
- **It is probabilistic.** The same input can give different output, and the output can be wrong while sounding sure.

This tutorial covers six components that address those limits.

```mermaid
flowchart LR
    U([User]) --> L
    subgraph Harness
        L[1. Agent loop]
        C[2. Context management]
        T[3. Tools]
        M[4. Memory]
        P[5. Permissions]
        V[6. Verification]
    end
    L <--> LLM([Model])
    C --> L
    M --> C
    L --> P --> T
    T --> L
    V -. measures .-> L
```

### 1. Agent loop

A single model call gives a single reply. An agent needs to act, look at what happened, and decide again. The loop does this: call the model, run any tool it asks for, add the result to the history, and repeat until it gives a final answer.

**Design question:** when should it stop? A real loop needs an exit besides the model saying it is done, such as a maximum number of steps.

### 2. Context management

The **context window** is everything the model can see in one request: instructions, history, tool definitions and tool results. It is finite, and filling it with irrelevant material can make answers worse. The harness chooses what goes in, using techniques such as trimming old messages, summarizing them or fetching information only when needed.

**Design question:** what can be dropped without losing something the agent will need later?

### 3. Tools

Tools are how the model affects the world. Each has a name, a description, a schema for its arguments and a function that does the work. The model reads the first three and writes a request. Only the harness runs the function, after checking the request.

**Design question:** are the descriptions clear enough to choose the right tool, and are the errors clear enough to recover from?

### 4. Memory

**Short-term memory** is the history of the current session. **Long-term memory** is what survives after it ends, saved somewhere such as a file or a database and put back into the context later. Context management decides what fits now; memory decides what is kept for the future.

**Design question:** what is worth saving, who can write it, and how is wrong or outdated information removed?

### 5. Permissions

A tool call is a request, not a command. A permission layer checks it before it runs and allows it, denies it or asks a human. The check lives in code because instructions in a prompt can be ignored or overridden, for example by text the agent reads from a file or web page (**prompt injection**).

**Design question:** what is the worst a call could do, and can it be undone?

### 6. Verification

Verification asks whether the agent did the right thing. During a run, the harness can check results, for example by running tests after a code change. Between runs, **evals** score the agent on a fixed set of cases, so you can tell whether a change to the prompt, tools or model helped.

**Design question:** how would you know it failed, without relying on the model's own word?

### How the components fit together

Each component is simple alone. A dependable agent comes from combining them: the **loop** drives the work, **context management** and **memory** decide what the model knows, **tools** let it act, **permissions** limit those actions, and **verification** tells you whether it worked.

The samples show one component at a time and are deliberately minimal. Each phase's README lists what its sample leaves out.

## Phases

Phase 1 is the starting point: a plain call to the model. Phases 2 to 7 add components 1 to 6 in order.

| Phase | Folder | What you learn |
|-------|--------|----------------|
| 1. The Raw Client | [`phase_01_raw_client/`](phase_01_raw_client/) | Calling the model over HTTP, the `messages` array, and why "memory" is just resending the history |
| 2. The Agent Loop | [`phase_02_agent_loop/`](phase_02_agent_loop/) | Describing tools with JSON schemas, running the tool the model asks for, and looping until it gives a final answer |
| 3. Context Management | [`phase_03_context_management/`](phase_03_context_management/) | Keeping the history bounded by summarizing older messages |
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
   uv run phase_03_context_management/main.py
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
├── phase_03_context_management/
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
