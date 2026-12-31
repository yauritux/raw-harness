import httpx

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "hermes3:latest"

# Define a tool schema for the model
# Note that tool schema might be vary for different LLM provider
# The one we use here for Ollama can be checked from https://docs.ollama.com/capabilities/tool-calling
TOOLS = [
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
                "required": ["city"],
            },
        },
    }
]


def mock_weather_tool(city: str) -> str:
    return f"The weather in {city} is 30°C and sunny."


def run_agent(user_prompt: str):
    messages = [{"role": "user", "content": user_prompt}]

    iter = 1
    while True:
        payload = {
            "model": MODEL,
            "messages": messages,
            "tools": TOOLS,
            "stream": False,
        }

        with httpx.Client(timeout=60.0) as client:
            resp = client.post(OLLAMA_URL, json=payload).json()

        message = resp["message"]

        # If the model wants to use a tool
        print(f"Iteration #{iter}:")
        if "tool_calls" in message and message["tool_calls"]:
            print(
                f"[Agent] decided to use tool: {message['tool_calls'][0]['function']['name']}"
            )

            # Execute the tool (in a real app, you'd dispatch based on name)
            args = message["tool_calls"][0]["function"]["arguments"]
            result = mock_weather_tool(args["city"])

            # Append the tool call and result to history
            messages.append(message)
            messages.append(
                {"role": "tool", "content": result, "name": "get_current_weather"}
            )
            iter += 1
        else:
            # Final text response
            print(f"[Agent Final]: {message['content']}")
            break


if __name__ == "__main__":
    run_agent("What is the weather in Jakarta today?")
