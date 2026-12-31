# Phase 4: Tools & Validation

The LLM is a probabilistic caller. It will generate malformed JSON or missing arguments. In this phase, we build a `ToolRegistry` that enforces strict JSON Schema validation *before* execution. If validation fails, we return the error to the LLM as a tool result, allowing it to self-correct.

## Run it

From the project root, after the [setup steps](../README.md#quickstart):

```bash
uv run phase_04_tools/main.py
```

The prompt tries to trick the model: *"My weight is 'heavy' and height is 'tall', what is my BMI?"* When the model passes those words to the tool, you see:

```text
[Agent] Calling calculate_bmi with {'weight': 'heavy', 'height': 'tall'}
[Tool Result] Validation Error: 'heavy' is not of type 'number'
```

The model sometimes answers in plain text instead of calling the tool. The script doesn't print that answer, so the run shows no output. Run it again.

## How it works

A tool schema tells the model what arguments to send, but nothing forces the model to follow it. The harness has to check.

`ToolRegistry` keeps each tool's handler and schema together:

- `register()` adds a tool, so its description sent to the model and the code that runs it are defined in one place.
- `execute()` looks up the tool by name, validates the arguments against its schema with [`jsonschema`](https://python-jsonschema.readthedocs.io/), and only then calls the handler. An unknown tool name or invalid arguments produce an error string instead.

```mermaid
flowchart TD
    A[Model returns a tool call] --> B{Tool registered?}
    B -- No --> C[Error: tool not found]
    B -- Yes --> D{Arguments match the schema?}
    D -- No --> E[Validation error]
    D -- Yes --> F[Run the handler]
```

The check is ordinary code, so the same arguments always get the same verdict, whatever the model does.

This sample stops after one step, with limits worth knowing:

- **No self-correction yet.** The result, including a validation error, is printed but not sent back to the model. To close the loop, append the model's reply and a `tool` message with the result, then call the model again, as in [Phase 2](../phase_02_agent_loop/).
- It runs only the first tool call in a reply.
- A schema checks types and required fields, not whether values make sense. A `height` of `0` passes and then crashes with `ZeroDivisionError`.
- It doesn't check for HTTP errors.

## Things to try

- Send the result back to the model in a loop, with a maximum number of iterations, and see whether it corrects itself or asks you for numbers.
- Print the model's text reply when there is no tool call.
- Add `"exclusiveMinimum": 0` to `weight` and `height`.
- Ask with real numbers, such as 70 kg and 1.75 m.
- Register a second tool.
