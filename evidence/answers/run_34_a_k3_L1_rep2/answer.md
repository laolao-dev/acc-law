# What `solve` computes

The exported `solve` first computes `n = Math.trunc(Number(input))`, then returns:

| Condition | Result |
| --- | --- |
| `n < -25` | `3*n - 7` |
| `-25 <= n < 30` | `4*abs(n + 95) - n + 19` |
| Otherwise | `(n + 75)*(n + 75) + 2*n - 14` |

REA's static application analysis parsed the JavaScript but left obfuscated semantic relationships unresolved. Evaluating only the rotated string-table decoder and lookup wrappers revealed `trunc`, `abs`, and the operator-helper keys in the final block of `solve`. Inlining those helpers and folding the hexadecimal constants exposed both strict cutoffs and all three formulas. Calls to the original export confirmed the results at `-26`, `-25`, `29.9`, and `30`: `-85`, `324`, `486`, and `11071`, respectively.
