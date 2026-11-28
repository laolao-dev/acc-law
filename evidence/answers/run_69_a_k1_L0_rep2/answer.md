`solve(x)` computes `3 * trunc(Number(x)) - 7`. Truncation is toward zero, so `-2.9` returns `-13`, not `-16`.

REA’s static application analysis reported one parsed JavaScript file and no parse failures. In `original/program.js:3`, the exported `solve` function explicitly coerces its argument with `Number`, truncates it with `Math.trunc`, then multiplies by three and subtracts seven. The CLI wrapper defaults to `"0"` and prints the result; it does not change the formula.

The Python port covers scalar inputs (with `None` representing JavaScript `null`) and preserves binary64 arithmetic, NaN, and infinities. It does not emulate JavaScript object-to-primitive coercion or CLI output formatting.
