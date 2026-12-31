# Phase 3: Context Management

LLMs have a finite context window. If we blindly append tool outputs, we will hit the limit and degrade performance. Here, we implement a simple sliding window: if the message history exceeds a threshold, we use a separate "summarizer" call to compress the oldest messages into a single summary, keeping the context fresh and bounded.