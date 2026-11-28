`solve(x)` converts its input to a JavaScript Number, truncates toward zero, and evaluates this piecewise function of the result `n`:

| Range of `n` | Result |
|---|---|
| `n < -80` | `3*n - 7` |
| `-80 <= n < -35` | `4*abs(n + 95) - n + 19` |
| `-35 <= n < 0` | `(n + 75)**2 + 2*n - 14` |
| `0 <= n < 40` | `-5*n + 41` |
| `40 <= n < 85` | `-3*abs(n + 30) + 2*n + 53` |
| `85 <= n` | `-(n + 10)**2 - 2*n + 80` |

REA statically parsed the single JavaScript file with no parse failures (evidence `ev_fe8c0b366479ac9b25d5f4f9bd1b344365f4a02098c2a0f21ed9c9b8e82f2931`). In `original/program.js:3`, the exported `solve` starts with `Math.trunc(Number(x))`; the five strict comparisons and final return give the ranges above. `NaN` fails every comparison and remains `NaN` in the final expression. The Python port covers scalar inputs, not JavaScript object coercion.
