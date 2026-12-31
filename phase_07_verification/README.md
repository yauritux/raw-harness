# Phase 7: Verification

How do you know your harness changes made the agent better or worse? You need an Eval Harness. In this phase, we define a set of golden test cases (input -> expected tool call). We run the agent against these cases and assert the results, providing a deterministic pass/fail score for the agent's behavior.

## Run it

From the project root, after the [setup steps](../README.md#quickstart):

```bash
uv run phase_07_verification/main.py
```

Typical output:

```text
--- Test Case 1: 'Set the temperature to 22 degrees' ---
✅ PASS

--- Test Case 2: 'Make it cooler, set to 18' ---
✅ PASS

🏁 Eval Score: 2/2
```

The script exits with code `0` when every case passes and `1` otherwise, so a CI pipeline can catch a lower score.

## How it works

Reading a few replies by eye doesn't tell you whether a change helped. An **eval harness** runs the same inputs every time and scores the results with code.

Each test case has an input, the expected tool and the expected argument:

```python
{
    "input": "Set the temperature to 22 degrees",
    "expected_tool": "set_thermostat",
    "expected_arg": 22,
}
```

For each case, the harness sends the input to the model and inspects the tool call it asks for. The tool is never run, because we are testing the model's **decision**.

```mermaid
flowchart TD
    A[Next test case] --> B[Send input and tools to the model]
    B --> C{Tool call returned?}
    C -- No --> F[FAIL]
    C -- Yes --> D{Name and temp match?}
    D -- No --> F
    D -- Yes --> E[PASS]
```

The **checks** are deterministic: the same tool call always gets the same verdict. The **model** isn't, so the score can differ between runs.

This is a deliberately simple version, with limits worth knowing:

- Each case runs once. Running it many times and reporting a pass rate is a better measure.
- Two easy cases can't show much. Both state the number outright.
- It checks only the first tool call.
- The comparison is strict: `"22"` as text doesn't match `22`.

## Things to try

- Add harder cases, such as "Make it two degrees warmer than 20".
- Add a case where no tool should be called, and support that in the assertions.
- Run each case 10 times and report the pass rate.
- Change the tool's `description` or the `MODEL`, and compare scores before and after.
