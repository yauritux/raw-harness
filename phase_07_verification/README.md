# Phase 7: Verification

How do you know your harness changes made the agent better or worse? You need an Eval Harness. In this phase, we define a set of golden test cases (input -> expected tool call). We run the agent against these cases and assert the results, providing a deterministic pass/fail score for the agent's behavior.