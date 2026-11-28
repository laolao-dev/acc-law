# What `solve` computes

`solve(events)` converts its argument to text and runs a three-state machine. It starts at state 0 with a score of 0, ignores characters other than lowercase `a`, `b`, and `c`, and returns the final state and score as `{state, count}`.

| Current state | `a` | `b` | `c` |
| --- | --- | --- | --- |
| 0 | (1, +1) | (1, +2) | (2, −1) |
| 1 | (2, +2) | (0, 0) | (0, +2) |
| 2 | (0, +3) | (2, +4) | (1, +4) |

Each cell gives `(next state, score change)`. REA's `analyze_javascript_application` parsed the single file without executing it (evidence `ev_b8da24dc034a144f150c1f6e2e3b752831576c09590a4d2b67066488d534d17c`). The `switch (state)` in `original/program.js:9` directly supplies the table. The Python port does not emulate custom JavaScript object coercion.
