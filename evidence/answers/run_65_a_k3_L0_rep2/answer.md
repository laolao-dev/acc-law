`solve(x)` converts its input to a JavaScript Number and truncates toward zero.
For the resulting `n`, it computes:

- `3*n - 7` when `n < -25`.
- `3*n + 399` when `-25 <= n < 30`, since `n + 95` is positive in that interval.
- `(n + 75)*(n + 75) + 2*n - 14` when `n >= 30`.

REA's static application analysis parsed one JavaScript file without errors or execution
(evidence `ev_9b6ef26691760ea529f542c83e99a25cdc928910dfab428f818148b4b115f027`).
The coercion, cutoffs, and return expressions are visible in `original/program.js:3`.
The CLI wrapper reads an argument (default `0`), calls `solve`, and prints the result.
Invalid numeric strings return `NaN`. The Python port preserves the original arithmetic
order for floating-point rounding and supports scalar inputs, not JavaScript object coercion.
