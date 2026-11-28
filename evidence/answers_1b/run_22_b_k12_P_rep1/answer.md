`solve(events)` runs a 12-state machine with a running count. It converts its input to a string, starts at state 0 with count 0, ignores characters other than `a`, `b`, and `c`, and returns both final values.

REA's static application analysis parsed `original/program.js` without executing it (parent evidence `ev_5c375dca20df696c006e1fbcebed23cc70ba4423bbbc365f1bef2b59d62f727a`). The source shows that the CLI calls `solve` and the module exports it (lines 185–191). The switch in `solve` (lines 9–179) gives these rules, with `s` denoting the state **before** the update:

| Event | Next state | Count change |
| --- | --- | --- |
| `a` | `(s + 1) mod 12` | `s + 1` |
| `b` | `(2s + 1) mod 12` | `s + 2` if `s` is even; `-floor(s / 2)` otherwise |
| `c` | `(s - 1) mod 12` | `-1`, `2`, or `4` for `s mod 3` equal to `0`, `1`, or `2`, respectively |

All 36 transitions were checked against the source switch. For example, `abc` visits states `1`, `3`, and `2` with count changes `+1`, `0`, and `-1`, returning `{"state": 2, "count": 0}`.
