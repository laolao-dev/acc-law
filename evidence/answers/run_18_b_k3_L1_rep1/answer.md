# What `solve` computes

`solve(value)` scans `String(value)` from left to right. It starts with state and count both zero, ignores everything except lowercase `a`, `b`, and `c`, and returns `{"state": final_state, "count": final_count}`. Each table entry is `(next state, count change)`.

| Current state | `a` | `b` | `c` |
| --- | --- | --- | --- |
| 0 | (1, +1) | (1, +2) | (2, −1) |
| 1 | (2, +2) | (0, 0) | (0, +2) |
| 2 | (0, +3) | (2, +4) | (1, +4) |

REA's static application analysis parsed `original/program.js` without executing it but left obfuscated relationships unresolved. I isolated the string-table decoder, resolved the comparison helpers and constant guards, and simplified the hexadecimal expressions in the switch on `_0x53e725`. The switch updates that state and `_0x546fe2`, and the decoded return keys are `state` and `count`.

The Python port supports strings and JSON-like inputs. It omits the string representations of numbers and null because neither contains lowercase `a`, `b`, or `c`.
