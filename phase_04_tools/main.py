from typing import Dict

import httpx
from jsonschema import ValidationError, validate

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "hermes3:latest"


class ToolRegistry:
    def __init__(self):
        self.tools = {}
        self.schemas = []

    def register(self, name: str, description: str, schema: Dict, handler: callable):
        self.tools[name] = handler
        self.schemas.append(
            {
                "type": "function",
                "function": {
                    "name": name,
                    "description": description,
                    "parameters": schema,
                },
            }
        )

    def execute(self, name: str, args: Dict) -> str:
        if name not in self.tools:
            return f"Error: Tool '{name}' not found."

        # Find the schema for this tool
        tool_schema = next(
            t["function"]["parameters"]
            for t in self.schemas
            if t["function"]["name"] == name
        )

        # DETERMINISTIC VALIDATION
        try:
            validate(instance=args, schema=tool_schema)
            return str(self.tools[name](**args))
        except ValidationError as e:
            # Return error to LLM so it can fix its arguments
            return f"Validation Error: {e.message}"


# Setup
registry = ToolRegistry()


def calculate_bmi(weight: float, height: float) -> str:
    bmi = weight / (height**2)
    return f"BMI is {bmi:.2f}"


registry.register(
    name="calculate_bmi",
    description="Calculate Body Mass Index",
    schema={
        "type": "object",
        "properties": {"weight": {"type": "number"}, "height": {"type": "number"}},
        "required": ["weight", "height"],
    },
    handler=calculate_bmi,
)


def run_agent(prompt: str):
    messages = [{"role": "user", "content": prompt}]
    payload = {
        "model": MODEL,
        "messages": messages,
        "tools": registry.schemas,
        "stream": False,
    }

    with httpx.Client(timeout=60.0) as client:
        resp = client.post(OLLAMA_URL, json=payload).json()

    msg = resp["message"]
    if "tool_calls" in msg:
        call = msg["tool_calls"][0]["function"]
        print(f"[Agent] Calling {call['name']} with {call['arguments']}")
        result = registry.execute(call["name"], call["arguments"])
        print(f"[Tool Result] {result}")


if __name__ == "__main__":
    # Try to trick the agent into passing a string instead of a number
    run_agent("My weight is 'heavy' and height is 'tall', what is my BMI?")
