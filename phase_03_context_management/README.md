# Phase 3: Context Management

LLMs have a finite context window. If we blindly append tool outputs, we will hit the limit and degrade performance. Here, we implement a simple sliding window: if the message history exceeds a threshold, we use a separate "summarizer" call to compress the oldest messages into a single summary, keeping the context fresh and bounded.

## Run it

From the project root, after the [setup steps](../README.md#quickstart):

```bash
uv run phase-03-context-management/main.py
```

## How it works

[Phase 1](../phase_01_raw_client/) showed that the harness resends the whole history on every request. That history keeps growing, and a model can only read so much at once (its **context window**). Phase 3 keeps the history short by replacing older messages with a summary.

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

- Include the previous summary in the text being summarized, then compare the summary after the fifth answer.
- Change `MAX_MESSAGES_BEFORE_SUMMARY` and see how often compression happens.
- Ask a final question about the first topic and see whether the model still remembers it.
