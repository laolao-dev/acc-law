# What `solve` computes

`solve(x)` converts `x` with JavaScript's `Number`, truncates toward zero, and returns `3 * n - 7`. For example, `solve(-2.9)` returns `-13`, and `solve("4.9")` returns `5`. Invalid numeric strings produce `NaN`.

REA's static application analysis parsed the only JavaScript file with no parse failures and did not execute it. The source gives the exact calculation at `original/program.js:3`; the CLI wrapper at `original/program.js:8` takes the first argument (default `"0"`) and prints the result. The Python port preserves scalar coercion and floating-point arithmetic; it does not emulate JavaScript object coercion or the CLI wrapper.
