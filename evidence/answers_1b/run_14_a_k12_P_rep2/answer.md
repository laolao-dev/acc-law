`solve(x)` converts its input to a JavaScript number, truncates toward zero,
and applies one of 12 formulas. The formulas cycle through linear,
absolute-value, and quadratic expressions. The cutoffs run from −110 to 110
in steps of 22. Each comparison is strict, so equality selects the next
piece: `solve(21.9)` is 136, but `solve(22)` is −18.

REA's static JavaScript application analysis parsed the sole file without
errors or execution (evidence `ev_316c50e9811acfab1ae896c376d809621b00bcbc1378e59a72e35a4b264b5c9b`).
In `original/program.js`, lines 3–39 show the coercion, comparisons, and
return expressions. Lines 41–47 show that the CLI calls `solve` and the
module exports it. None of the later helpers is called by `solve`.

The Python port targets scalar inputs and preserves double-precision
arithmetic; it does not emulate JavaScript object-to-primitive coercion.
