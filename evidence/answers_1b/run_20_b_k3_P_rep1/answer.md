`solve` is a three-state machine with a running count. It starts at `(0, 0)`, scans the input as text, and returns the final `state` and `count`. Characters other than lowercase `a`, `b`, and `c` leave both unchanged.

REA's static JavaScript application analysis parsed the one file without executing it (evidence `ev_788ee9d4dae063ec1833b4fe8d4989be9bd99f26bd34bfd3fe56f60696799e28`). The CLI calls `solve` at `original/program.js:59`, and the CommonJS export exposes it at line 65. The `String(events)` loop and `switch` starting at `original/program.js:3` give this table:

| Current state | `a` | `b` | `c` |
| --- | --- | --- | --- |
| 0 | (1, +1) | (1, +2) | (2, −1) |
| 1 | (2, +2) | (0, 0) | (0, +2) |
| 2 | (0, +3) | (2, +4) | (1, +4) |

Each cell is `(next state, count change)`. For example, `a?bc` returns `{"state": 2, "count": 0}`.
