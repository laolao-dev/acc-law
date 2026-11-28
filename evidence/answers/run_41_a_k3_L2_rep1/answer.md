# What `solve` computes

`original/program.js:861` exports `dispatchPendingEpochYr6` as `solve`, and the CLI calls the same function at line 813. It converts its input with `Math.trunc(Number(input))`, then applies this piecewise formula to the result `n`:

| Condition | Result |
| --- | --- |
| `n < -25` | `3n - 7` |
| `-25 <= n < 30` | `4 * abs(n + 95) - n + 19` |
| `n >= 30` | `(n + 75)² + 2n - 14` |

The runtime seed is odd (`original/program.js:491` forces its low bit to 1). The input modifies only higher bits, and every XOR mask in the entry point is even. Thus each masked square is `1` modulo `8`. This eliminates the optional branch at line 648 and selects fixed constants in the return expressions. Evaluating those constants with JavaScript's 32-bit `Math.imul` yields `25, 30, 95, 19, 75, 75`. The unconditional ring-buffer update has no effect on the returned number. `answer.py` reproduces that return value for primitive inputs, including NaN propagation, without copying the unrelated state updates.

REA source recovery was unavailable because Wakaru was not configured, and REA application analysis timed out. The evidence above comes from the local source.
