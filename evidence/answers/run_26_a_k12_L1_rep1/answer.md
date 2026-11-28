# What `solve` computes

`solve(value)` converts its input with `Number` and truncates toward zero with `Math.trunc`. It then evaluates one of 12 formulas (linear, absolute-value, or quadratic), selected by strict upper bounds from −110 to 110 in steps of 22. For example, the `[0, 22)` branch returns `7n − 11`, while the final branch returns `2(n − 115)² − n + 33`.

REA's JavaScript application analysis parsed `original/program.js` without errors but left dynamic semantics unresolved. Decoding the rotated string table exposed `Math.trunc`, `Math.abs`, and the helper names. The helpers reduce to arithmetic and comparisons; comparisons between fixed strings select the live arms of the apparent extra branches. The preceding anti-debugging code does not supply a value to the numeric calculation.

`answer.py` reproduces the calculation for scalar inputs using binary64 arithmetic. It does not emulate JavaScript object-to-primitive coercion or the CLI wrapper.
