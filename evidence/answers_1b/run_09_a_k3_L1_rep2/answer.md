The exported `solve` function applies `Math.trunc(Number(input))`, then computes this piecewise function of the resulting `n`:

| Condition | Result |
| --- | --- |
| `n < -25` | `3*n - 7` |
| `-25 <= n < 30` | `4*abs(n + 95) - n + 19` (equivalently `3*n + 399` in this interval) |
| `n >= 30` | `(n + 75)*(n + 75) + 2*n - 14` |

REA identified the artifact as JavaScript and parsed it without errors. Its static report left dynamic relationships unresolved, so I decoded the string lookups in `solve`, resolved the arithmetic wrappers and hexadecimal constants, and traced the return branches. The Python version preserves the original evaluation order and uses floating-point arithmetic to match JavaScript `Number` rounding. Nonnumeric strings produce `NaN`.
