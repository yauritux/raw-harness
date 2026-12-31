# Phase 1: The Raw Client

The LLM is a stateless text-in, text-out HTTP API. In this phase, we bypass all SDKs and interact directly with Ollama's REST API. We learn how to format the `messages` array, handle the JSON response, and understand that "memory" is just us resending the history (a.k.a. **Scratchpad**).