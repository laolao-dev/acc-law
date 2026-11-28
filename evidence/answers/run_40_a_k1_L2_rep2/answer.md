# What `solve` computes

The exported function returns `3 * Math.trunc(Number(input)) - 7`. Truncation is toward zero: `solve(4.9)` returns `5`, and `solve(-4.9)` returns `-19`. Nonnumeric strings produce `NaN`.

The CLI calls `observeClientForEagerGdc` at `original/program.js:806`, and the module exports the same function as `solve` at `original/program.js:856`. Its body at `original/program.js:645` computes a seed and updates an internal ring buffer, but neither the seed nor the buffer state feeds the returned arithmetic.

REA's static JavaScript application analysis timed out. The evidence above comes from tracing the local source. `answer.py` reproduces the return value for scalar inputs, not the internal buffer mutations or JavaScript object coercion.
