The entry point is `solve(x)`: `original/program.js:14` calls it from the CLI, and `original/program.js:20` exports it. REA's static application analysis parsed the single JavaScript file with no parse failures and did not execute it. The formula comes directly from the function body at `original/program.js:3`.

The function converts its input with `Number` and truncates toward zero. Calling that result `n`, it returns:

- `3n - 7` when `n < -25`;
- `4|n + 95| - n + 19` when `-25 <= n < 30`;
- `(n + 75)² + 2n - 14` otherwise.

`answer.py` preserves the arithmetic order and floating-point behavior for scalar inputs (numbers, strings, booleans, and null). It does not emulate JavaScript object coercion.
