# Phase 6: Permissions

Security in agents is about intercepting intent before execution. We implement a `PolicyEngine` that sits between the Agent Loop and the Tool Registry. It evaluates tool calls against a policy dictionary. Read operations are allowed, but destructive operations require human approval (Human-in-the-Loop).