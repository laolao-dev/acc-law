`solve(x)` converts `x` to a JavaScript number, truncates toward zero, then returns `3 * n - 7`. For example, `-2.9` becomes `-2`, so the result is `-13`.

REA's `analyze_javascript_application` parsed one JavaScript file with no parse failures, without executing it. The formula is explicit in `original/program.js:3`: `Math.trunc(Number(x))` produces `n`, and the next line returns `3 * n - 7`. The CLI converts the first argument with `Number` before passing it to `solve`, defaulting to `"0"` when there is no argument.

The Python port preserves floating-point arithmetic and scalar coercion, including `NaN` and infinities. It does not emulate JavaScript array or custom object coercion.
