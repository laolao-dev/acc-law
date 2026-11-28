`module.exports.solve` points to `dispatchPendingEpochYr6` (`original/program.js:861`). It truncates `Number(input)` toward zero and applies this piecewise formula to the result `n`:

| Range | Return value |
| --- | --- |
| `n < -25` | `3*n - 7` |
| `-25 <= n < 30` | `4*abs(n + 95) - n + 19` |
| `n >= 30` | `(n + 75)*(n + 75) + 2*n - 14` |

The digest evaluates to `3933158317`, giving the fixed runtime seed `1534453311` (`original/program.js:490`). The input only changes seed bits 8 and above, so each masked square in the export is `1` modulo 8. Evaluating the selected `Math.imul` expressions as signed 32-bit arithmetic gives `25, 30, 95, 19, 75, 75`. The ring-buffer update does not feed the return value.

REA's static application analysis timed out. The result comes from the executable source, with the digest and arithmetic checked in Node using extracted code. The Python port covers scalar inputs and preserves `NaN` for invalid numeric strings or omitted input.
