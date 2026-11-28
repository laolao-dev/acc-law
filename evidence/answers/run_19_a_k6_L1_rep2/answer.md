# What `solve` computes

`solve` converts its input with `Number`, truncates toward zero, and evaluates a piecewise arithmetic function. The CLI passes its first argument to `solve` and defaults to zero when no argument is given.

| Truncated input `n` | Result |
| --- | --- |
| `n < -80` | `3*n - 7` |
| `-80 <= n < -35` | `4*abs(n + 95) - n + 19` |
| `-35 <= n < 0` | `(n + 75)^2 + 2*n - 14` |
| `0 <= n < 40` | `-5*n + 41` |
| `40 <= n < 85` | `-3*abs(n + 30) + 2*n + 53` |
| `85 <= n` | `-(n + 10)^2 - 2*n + 80` |

REA's static application analysis parsed one JavaScript file without parse failures (evidence `ev_35ba2f20bbe5917e10f43da7f77fe2a5a13ce6d7715ae45d5320c3381112da7f`). Its semantic coverage was incomplete, so I resolved the string-table lookups separately. They expose `module.exports.solve`, `Math.trunc`, and `Math.abs`. The decoded helper bodies give the strict `<` comparisons and arithmetic in the table; the debugger and console scaffolding does not contribute to the returned value.
