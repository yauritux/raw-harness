import sys
from typing import Dict

import httpx

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "hermes3:latest"

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "set_thermostat",
            "description": "Set the smart home thermostat temperature",
            "parameters": {
                "type": "object",
                "properties": {"temp": {"type": "integer"}},
                "required": ["temp"],
            },
        },
    }
]


def run_agent_once(prompt: str) -> Dict:
    messages = [{"role": "user", "content": prompt}]
    payload = {
        "model": MODEL,
        "messages": messages,
        "tools": TOOLS,
        "stream": False,
    }

    with httpx.Client(timeout=60.0) as client:
        response = client.post(OLLAMA_URL, json=payload)
        response.raise_for_status()
        return response.json()


# --- EVAL HARNESS ---
def run_evals() -> bool:
    # Define test cases
    test_cases = [
        {
            "input": "Set the temperature to 22 degrees",
            "expected_tool": "set_thermostat",
            "expected_arg": 22,
        },
        {
            "input": "Make it cooler, set to 18",
            "expected_tool": "set_thermostat",
            "expected_arg": 18,
        },
    ]

    passed = 0
    for i, tc in enumerate(test_cases):
        print(f"\n--- Test Case {i+1}: '{tc['input']}' ---")
        resp = run_agent_once(tc["input"])
        msg = resp["message"]

        if "tool_calls" in msg:
            call = msg["tool_calls"][0]["function"]
            tool_name = call["name"]
            arg_val = call["arguments"].get("temp")

            # Deterministic Assertions
            if tool_name == tc["expected_tool"] and arg_val == tc["expected_arg"]:
                print("✅ PASS")
                passed += 1
            else:
                print(
                    f"❌ FAIL: Expected {tc['expected_tool']}({tc['expected_arg']}), got {tool_name}({arg_val!r})"
                )
        else:
            print("❌ FAIL: Agent did not call a tool.")

    print(f"\n🏁 Eval Score: {passed}/{len(test_cases)}")
    return passed == len(test_cases)


if __name__ == "__main__":
    sys.exit(0 if run_evals() else 1)
