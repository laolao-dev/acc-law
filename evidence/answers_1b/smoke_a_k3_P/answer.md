# What `solve` computes

The function converts its input to a JavaScript number and truncates it toward zero. For the resulting value `n`, it returns:

| Range | Result |
| --- | --- |
| `n < -25` | `3n - 7` |
| `-25 <= n < 30` | `3n + 399` |
| `n >= 30` | `(n + 75)² + 2n - 14` |

The middle expression simplifies because `n + 95` is positive throughout that branch. NaN fails both comparisons and propagates through the final expression.

REA's `analyze_javascript_application` parsed one JavaScript file without errors (parent evidence `ev_0e63359714b59337ef32ed98e47eaca7e929b3baaf91df8c8b7b9a96126a33c8`). The equations come from the three returns in `original/program.js:3`. The CLI calls `solve` at `original/program.js:16`, and the module exports it at `original/program.js:20`. The other functions are not called by `solve`.

The Python port preserves binary64 arithmetic and scalar coercion; it does not emulate JavaScript object-to-number conversion.
