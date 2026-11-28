# What `solve` computes

`original/program.js` exports `solve`, a piecewise numeric function. It coerces its argument with `Number`, then truncates toward zero with `Math.trunc`. It selects the first strict upper bound that the truncated value falls below: `-110, -88, -66, -44, -22, 0, 22, 44, 66, 88, 110`. The intervals use linear, absolute-value, or quadratic expressions. The fallback is `2 * (n - 115) * (n - 115) - n + 33`.

REA’s `analyze_javascript_application` parsed the one script without executing it (parent evidence `ev_ccc763ac7b127b7b9e35c60ea2be3d7a3a55bc02172b7a869445a4b2c7eb73c1`); its static summary left obfuscated lookups unresolved. I evaluated the string-table decoder separately, substituted its lookup results, and traced the comparison and arithmetic helpers. For example, the first live arm is `3 * n - 7`, while the `[0, 22)` arm is `7 * n - 11`. Comparisons between fixed decoded strings identify the dead arms; the debugger and console scaffolding does not contribute to the return value.

`answer.py` reproduces the numeric result for scalar inputs, not JavaScript object coercion or the obfuscation’s side effects.
