# What `solve` computes

REA's JavaScript application analyzer identified `original/program.js` as CommonJS and located its export at line 20 (evidence `ev_d93208c55fb0e17029f12001807337aaf0f92f8f115ad0e12e9ad35c972d26a7`). The source shows that the export exposes `solve`, which the CLI calls with its first argument, defaulting to `0` (lines 14–20).

Lines 3–12 convert the input to a JavaScript number and truncate it toward zero, giving `n`. The function then returns:

- `3n − 7` if `n < −25`.
- `4|n + 95| − n + 19` if `−25 ≤ n < 30`. Here `n + 95` is positive, so this simplifies to `3n + 399`.
- `(n + 75)² + 2n − 14` otherwise. `NaN` also takes this path because both comparisons are false, and the arithmetic propagates it.

The Python port preserves the original arithmetic order and uses floating-point arithmetic to match JavaScript numbers. It handles scalar inputs, not JavaScript object-to-primitive coercion.
