# Phase 2: The Agent Loop

The core of an agent is an iterative loop. We send a prompt and a list of available tools (as JSON schemas). If the model decides to use a tool, it returns a structured `tool_calls` object. We execute the tool, append the result to the context, and loop until the model gives a final text answer.

## Run it

From the project root, after the [setup steps](../README.md#quickstart):

```bash
uv run phase_02_agent_loop/main.py
```

## How it works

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

## Things to try

- Add a second tool and dispatch on the tool name.
- Ask something that needs no tool and see whether the model still calls one.
- Add a maximum number of iterations to the loop.
- Change `MODEL` in `main.py` to another model that supports tool calling.
