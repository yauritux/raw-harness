# Phase 2: The Agent Loop

The core of an agent is an iterative loop. We send a prompt and a list of available tools (as JSON schemas). If the model decides to use a tool, it returns a structured `tool_calls` object. We execute the tool, append the result to the context, and loop until the model gives a final text answer.