# Phase 5: Memory

Short-term memory is the current message list. Long-term memory requires persistence. Here, we give the agent a `save_memory` tool to write facts to a JSON file. On startup, the agent reads this file and injects it into the system prompt, giving it continuity across sessions.

## Run it

From the project root, after the [setup steps](../README.md#quickstart):

```bash
uv run phase_05_memory/main.py
```

The script runs the agent twice. The first run asks it to remember that the user's favorite IoT protocol is MQTT. The second asks what that protocol is. Typical output:

```text
[Agent] Saving: The user's favorite IoT protocol is MQTT.
[System] Memory saved.
[Agent] You're welcome! Your favorite IoT protocol is now remembered as MQTT.

--- Restarting Agent ---
[Agent] Your favorite IoT protocol is MQTT.
```

The second run starts with a new message list, so it can only know the answer from the file. The "restart" happens inside one process. Running the script again is a real restart, and reports `Already in memory.` if the model words the fact the same way.

The facts are stored in `agent_memory.json` in the folder you run the command from. Git ignores it. Delete it to start over.

## How it works

The model itself still remembers nothing. The harness does it in two halves:

- **Writing:** the model calls `save_memory` with a fact, and the harness appends it to `agent_memory.json`, skipping exact duplicates.
- **Reading:** at the start of each run, `load_memory()` puts every saved fact into the system prompt.

```mermaid
sequenceDiagram
    participant H as Harness
    participant F as agent_memory.json
    participant O as Ollama
    H->>F: load memories
    H->>O: system prompt + "Remember ..." + tools
    O-->>H: tool_calls: save_memory(fact)
    H->>F: append fact
    H->>O: history + tool result
    O-->>H: confirmation
    Note over H: new run, empty history
    H->>F: load memories
    H->>O: system prompt with the fact + question
    O-->>H: answer
```

The harness also limits when the model can write, rather than relying on the instructions alone:

- `save_memory` is offered only if the prompt contains the word "remember", and only on the first step. A question can't overwrite or add memories by accident.
- The loop stops after `max_steps` (3) model calls.
- An empty or missing `fact` is rejected, and the error is sent back to the model.

This is a deliberately simple version, with limits worth knowing:

- The keyword check is crude. "Note that I use MQTT" saves nothing, while "Do you remember my protocol?" offers the tool.
- Every memory goes into every prompt, so the prompt grows with the file.
- Duplicates are matched exactly, so the same fact in different words is stored twice.
- There is no way to update or delete a memory.
- It doesn't check for HTTP errors or a damaged memory file.

## Things to try

- Save a second fact, then ask about both.
- Edit `agent_memory.json` by hand and see how the answer changes.
- Ask the agent to "note" something instead of "remember" it.
- Add a `delete_memory` tool.
