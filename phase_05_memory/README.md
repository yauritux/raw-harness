# Phase 5: Memory

Short-term memory is the current message list. Long-term memory requires persistence. Here, we give the agent a `save_memory` tool to write facts to a JSON file. On startup, the agent reads this file and injects it into the system prompt, giving it continuity across sessions.