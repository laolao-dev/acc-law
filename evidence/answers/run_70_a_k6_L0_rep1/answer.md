# What `solve` computes

The exported `solve(x)` converts its input with `Number(x)`, truncates toward zero, and evaluates the first matching row. The Python port models scalar inputs, including numeric strings, booleans, and `None` (JavaScript `null`).

| Truncated value `n` | Result |
| --- | --- |
| `n < -80` | `3*n - 7` |
| `-80 <= n < -35` | `4*abs(n + 95) - n + 19` |
| `-35 <= n < 0` | `(n + 75)*(n + 75) + 2*n - 14` |
| `0 <= n < 40` | `-5*n + 41` |
| `40 <= n < 85` | `-3*abs(n + 30) + 2*n + 53` |
| Otherwise | `-(n + 10)*(n + 10) - 2*n + 80` |

REA's `analyze_javascript_application` parsed one 633-byte JavaScript file with no parse failures and did not execute it. In `original/program.js`, lines 3–21 show the coercion, ordered strict comparisons, and return expressions; the remaining lines contain the CLI wrapper and CommonJS export. `NaN` fails every comparison and produces `NaN` in the fallback expression.
