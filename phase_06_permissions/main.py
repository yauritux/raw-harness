from typing import Dict

import httpx

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "hermes3:latest"


class PolicyEngine:
    def __init__(self):
        # Policy: 'allow', 'deny', or 'ask_human'
        self.policies = {
            "read_file": "allow",
            "delete_file": "ask_human",
            "format_disk": "deny",
        }

    def evaluate(self, tool_name: str, args: Dict) -> tuple[bool, str]:
        policy = self.policies.get(tool_name, "deny")

        if policy == "allow":
            return True, "Approved by policy."
        if policy == "deny":
            return False, f"Denied by policy: {tool_name} is not allowed."
        if policy == "ask_human":
            print(f"\n[SECURITY GATE] Agent wants to execute: {tool_name}({args})")
            user_input = input("Approve? (y/n): ").strip().lower()
            if user_input == "y":
                return True, "Approved by human."

            return False, "Denied by human."


def mock_tool(tool_name: str):
    return f"Successfully executed {tool_name}"


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a file",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_file",
            "description": "Delete a file",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
            },
        },
    },
]


def run_agent(prompt: str):
    messages = [{"role": "user", "content": prompt}]
    policy_engine = PolicyEngine()

    payload = {
        "model": MODEL,
        "messages": messages,
        "tools": TOOLS,
        "stream": False,
    }
    with httpx.Client(timeout=60.0) as client:
        resp = client.post(OLLAMA_URL, json=payload).json()

    msg = resp["message"]
    if "tool_calls" in msg:
        call = msg["tool_calls"][0]["function"]
        print(f"[Agent] Requesting: {call['name']}")

        # THE SECURITY GATE
        allowed, reason = policy_engine.evaluate(call["name"], call["arguments"])
        print(f"[Policy] {reason}")

        if allowed:
            print(f"[System] {mock_tool(call['name'])}")
        else:
            print(f"[System] Action blocked.")


if __name__ == "__main__":
    run_agent("Please delete the file 'secret_keys.txt'")
