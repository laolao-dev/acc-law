# What `solve` computes

`solve(events)` converts its input to text and scans it left to right. It starts at state `0` with count `0`, ignores characters other than lowercase `a`, `b`, and `c`, and returns the final `{state, count}`.

Each cell gives `(next state, count change)`:

| Current state | `a` | `b` | `c` |
| --- | --- | --- | --- |
| 0 | (1, +1) | (1, +2) | (2, −1) |
| 1 | (2, +2) | (0, 0) | (0, +2) |
| 2 | (0, +3) | (2, +4) | (1, +4) |

REA’s `analyze_javascript_application` parsed the single JavaScript file without executing it and reported no parse failures. The transition table comes from the three `switch` cases in `original/program.js`; the final `return` confirms the result fields. For example, `"cbb"` enters state `2` on `c` and stays there for both `b`s, giving a count of `−1 + 4 + 4 = 7`.
