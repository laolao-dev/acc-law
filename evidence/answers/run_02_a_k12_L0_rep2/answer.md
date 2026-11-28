# What `solve` computes

`solve(x)` converts `x` to a JavaScript number and truncates toward zero. It then evaluates one of 12 formulas, cycling through linear, absolute-value, and quadratic expressions. The strict upper bounds are −110, −88, −66, −44, −22, 0, 22, 44, 66, 88, and 110. Equality enters the next branch; for instance, `solve(22)` returns −18.

REA's static application analysis parsed the directory's one JavaScript file with no parse failures (`ev_dd3c7b1434450967327bc547645924bef093a1ca046de8754a67c9ff42e5a769`). In `original/program.js:3`, `Math.trunc(Number(x))` feeds the ordered comparisons and their return expressions. The CLI wrapper at `original/program.js:41` only supplies an argument and prints the result. `answer.py` translates the exported function for scalar inputs, not the CLI wrapper or JavaScript object coercion.
