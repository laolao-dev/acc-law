The exported `solve` is a three-state machine with a running count.
Both start at zero. It scans `String(input)` and ignores characters
other than lowercase `a`, `b`, and `c`. The result is `{state, count}`.

| Current state | `a` (next, delta) | `b` (next, delta) | `c` (next, delta) |
| --- | --- | --- | --- |
| 0 | (1, +1) | (1, +2) | (2, −1) |
| 1 | (2, +2) | (0, 0) | (0, +2) |
| 2 | (0, +3) | (2, +4) | (1, +4) |

`original/program.js:904` exports `traceTicketForLocalTza` as `solve`,
and the CLI calls the same function at line 856. The switch beginning at
line 657 gives the table directly. The preliminary ring-buffer operations
do not supply values to the loop or its return object.

REA's JavaScript application analysis timed out, so the evidence above
comes from the shipped JavaScript source.
