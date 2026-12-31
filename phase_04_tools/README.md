# Phase 4: Tools & Validation

The LLM is a probabilistic caller. It will generate malformed JSON or missing arguments. In this phase, we build a `ToolRegistry` that enforces strict JSON Schema validation *before* execution. If validation fails, we return the error to the LLM as a tool result, allowing it to self-correct.