# What `solve` computes

`solve` converts its input with `Number`, truncates toward zero, then evaluates one of twelve formulas. It selects the first matching strict upper bound: −110, −88, −66, −44, −22, 0, 22, 44, 66, 88, or 110. For example, on `[0, 22)` the formula is `7n - 11`; from 110 onward it is `2(n - 115)² - n + 33`, where `n` is the truncated input.

REA's JavaScript application analysis parsed `original/program.js` without executing it (`ev_ccc763ac7b127b7b9e35c60ea2be3d7a3a55bc02172b7a869445a4b2c7eb73c1`). The static graph left dynamic lookups unresolved. Evaluating the string decoder separately resolved `Math.trunc`, `Math.abs`, and the operator helper keys. The decoded branch guards compare constant strings, which makes their decoy arms unreachable.

The Python implementation matches the extracted JavaScript computation on 1,001 quarter-step inputs from −125 to 125, covering every cutoff. It implements scalar coercion and the numeric result, not the surrounding obfuscation code.
