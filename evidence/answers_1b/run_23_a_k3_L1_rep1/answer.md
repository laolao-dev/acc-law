# What `solve` computes

The function coerces its scalar input with JavaScript `Number` and truncates toward zero. For the resulting value `n`, it returns:

| Range | Result |
| --- | --- |
| `n < -25` | `3*n - 7` |
| `-25 <= n < 30` | `4*abs(n + 95) - n + 19` |
| `n >= 30` | `(n + 75)*(n + 75) + 2*n - 14` |

REA's `analyze_javascript_application` parsed `original/program.js` as inert JavaScript with no parse failures (evidence `ev_2cb00d5effd9d0cdf087679f69a52d6b13026db55b03a5a40034322fa40735c6`). Its source recovery provider was unavailable, so I evaluated the extracted string-table initialization and decoder to resolve the names in the return block. The decoded `Math.trunc(Number(...))`, comparison and arithmetic wrappers, and folded hexadecimal constants give the three cases above. The preceding anti-debugging and console code does not contribute to the numeric result and is not reproduced.

Direct calls to the original and the Python translation agreed at both branch boundaries, on fractional and string inputs, and on NaN and infinities.
