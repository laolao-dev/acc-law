The exported `solve` coerces its argument with `Number`, truncates toward zero,
and evaluates a six-piece arithmetic function. For the truncated value `n`:

| Range | Return value |
| --- | --- |
| `n < -80` | `3*n - 7` |
| `-80 <= n < -35` | `4*abs(n + 95) - n + 19` |
| `-35 <= n < 0` | `(n + 75)^2 + 2*n - 14` |
| `0 <= n < 40` | `-5*n + 41` |
| `40 <= n < 85` | `-3*abs(n + 30) + 2*n + 53` |
| Otherwise | `-(n + 10)^2 - 2*n + 80` |

REA's static application analysis parsed the script without errors (evidence
`ev_c7fd8e43e19605108e0533c99c6083e1f76729e6b8cbeddaa73b52828dee5681`),
but left dynamic relationships unresolved. Its source-recovery provider was
unavailable. Resolving the string lookups and inlining the comparison and
arithmetic wrappers exposed the five ordered tests after `Math.trunc` and
their return expressions. The Python port supports scalar inputs and does not
reproduce the anti-debugging or console side effects.
