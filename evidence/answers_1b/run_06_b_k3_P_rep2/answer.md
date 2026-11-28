# What `solve` computes

`solve(events)` starts with `state = 0` and `count = 0`, scans `String(events)`
from left to right, and returns both final values. Characters other than
lowercase `a`, `b`, and `c` change neither value.

| Current state | `a` | `b` | `c` |
| --- | --- | --- | --- |
| 0 | (1, +1) | (1, +2) | (2, −1) |
| 1 | (2, +2) | (0, 0) | (0, +2) |
| 2 | (0, +3) | (2, +4) | (1, +4) |

Each pair is `(next state, change in count)`.

**Evidence:** REA's `analyze_javascript_application` parsed the JavaScript
without running it (evidence ID
`ev_788ee9d4dae063ec1833b4fe8d4989be9bd99f26bd34bfd3fe56f60696799e28`).
The assignments in the `switch` at `original/program.js:9` give the table
directly. The CLI calls `solve` and prints its return value as JSON, and
`module.exports` exposes `solve`. The later helpers are not called by `solve`.
