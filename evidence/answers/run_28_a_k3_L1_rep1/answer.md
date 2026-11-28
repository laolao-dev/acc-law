# What `solve` computes

The exported function sets `n = Math.trunc(Number(input))`, then returns:

| Condition | Result |
| --- | --- |
| `n < -25` | `3*n - 7` |
| `-25 <= n < 30` | `4*abs(n + 95) - n + 19` |
| Otherwise | `(n + 75)*(n + 75) + 2*n - 14` |

REA's JavaScript application analysis parsed `original/program.js` without executing it (retained evidence `ev_2cb00d5effd9d0cdf087679f69a52d6b13026db55b03a5a40034322fa40735c6`). The static graph left dynamic property names unresolved, so I evaluated the string-table decoder and its lookup wrappers separately. The decoded names expose `trunc`, `abs`, and helper bodies that implement the comparisons and arithmetic above. Running the original export in a restricted VM confirmed `solve(-26) = -85`, `solve(-25.9) = 324`, `solve(29.9) = 486`, and `solve(30) = 11071`.
