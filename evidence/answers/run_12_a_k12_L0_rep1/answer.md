# What `solve` computes

`solve(x)` converts its input with `Number(x)`, truncates toward zero, then evaluates a 12-piece function of the resulting value. The pieces cycle through linear, absolute-value, and quadratic formulas. The cutoffs run from −110 to 110 in steps of 22. Each comparison is strict, so equality selects the next piece. For example, `solve(21.9)` returns `136`, but `solve(22)` returns `-18`.

REA's `analyze_javascript_application` parsed the single JavaScript file without errors or execution (parent evidence `ev_dd3c7b1434450967327bc547645924bef093a1ca046de8754a67c9ff42e5a769`). The function body in `original/program.js` supplies the coercion, comparisons, and exact formulas; the final export identifies `solve` as the callable. The Python port preserves binary64 arithmetic and supports primitive numeric inputs, strings, booleans, and `None` (JavaScript `null`); it does not emulate JavaScript object coercion.
