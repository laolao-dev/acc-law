# What `solve` computes

It converts its input to a JavaScript `Number`, truncates toward zero to get `n`, and returns:

| Range | Result |
| --- | --- |
| `n < -25` | `3*n - 7` |
| `-25 <= n < 30` | `4*abs(n + 95) - n + 19` |
| `n >= 30` | `(n + 75)*(n + 75) + 2*n - 14` |

REA's static application analysis parsed one JavaScript file with no failures (evidence `ev_0e63359714b59337ef32ed98e47eaca7e929b3baaf91df8c8b7b9a96126a33c8`). The definition at `original/program.js:3` shows the conversion and all three returns. The CLI calls `solve` at line 16 and the module exports it at line 20; neither path uses the later helpers.

The Python port preserves floating-point arithmetic and primitive coercions, including numeric strings, booleans, and `None` (JavaScript `null`). It does not emulate JavaScript object-to-primitive conversion.
