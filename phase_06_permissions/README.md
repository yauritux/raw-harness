# Phase 6: Permissions

Security in agents is about intercepting intent before execution. We implement a `PolicyEngine` that sits between the Agent Loop and the Tool Registry. It evaluates tool calls against a policy dictionary. Read operations are allowed, but destructive operations require human approval (Human-in-the-Loop).

## Run it

From the project root, after the [setup steps](../README.md#quickstart):

```bash
uv run phase_06_permissions/main.py
```

The script asks the agent to delete `secret_keys.txt`. It stops and waits for your answer:

```text
[Agent] Requesting: delete_file

[SECURITY GATE] Agent wants to execute: delete_file({'path': 'secret_keys.txt'})
Approve? (y/n): n
[Policy] Denied by human.
[System] Action blocked.
```

Answer `y` to approve. **Nothing is deleted either way:** `mock_tool` only returns a success message.

## How it works

A tool call is only a request. The harness decides whether to carry it out, and `PolicyEngine` makes that decision before any tool runs.

| Tool | Policy | What happens |
|------|--------|--------------|
| `read_file` | `allow` | Runs without asking |
| `delete_file` | `ask_human` | Runs only if you type `y` |
| `format_disk` | `deny` | Never runs |
| Anything else | `deny` (default) | Never runs |

```mermaid
flowchart TD
    A[Model returns a tool call] --> B{Policy for this tool}
    B -- allow --> E[Run the tool]
    B -- ask_human --> C{You type y?}
    B -- deny or not listed --> D[Block]
    C -- Yes --> E
    C -- No --> D
```

Two choices make the gate safer:

- **Default deny.** A tool with no policy is blocked, so forgetting to add one fails safely.
- **Only `y` approves.** Pressing Enter or typing anything else denies.

The rules live in code, outside the prompt, so nothing the model says can change them.

`format_disk` has a policy but isn't in `TOOLS`, so the model is never offered it.

This is a deliberately simple version, with limits worth knowing:

- The policy looks only at the tool name, not the arguments. Every `read_file` call is allowed, including one that reads a secrets file.
- The model is never told the outcome. The script makes one request and exits, so it can't react to a denial.
- It runs only the first tool call in a reply.
- If the model answers in text instead of calling a tool, nothing is printed.
- A misspelled policy value, such as `"alow"`, isn't handled and crashes the script.
- It doesn't check for HTTP errors or validate arguments as [Phase 4](../phase_04_tools/) does.

## Things to try

- Change the prompt to read a file, and see that no approval is asked.
- Deny `read_file` for paths that look like secrets.
- Send the outcome back to the model as a `tool` message, and see how it responds to a denial.
- Combine the gate with Phase 4's `ToolRegistry`, so calls are validated and then authorized.
