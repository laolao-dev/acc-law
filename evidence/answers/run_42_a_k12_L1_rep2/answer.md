`solve` converts its input with `Number`, truncates it toward zero, then evaluates one of twelve linear, absolute-value, or quadratic expressions. The cutoffs are `-110, -88, -66, -44, -22, 0, 22, 44, 66, 88, 110`. Each comparison is strict, so an input exactly at a cutoff uses the next branch.

REA's `analyze_javascript_application` parsed `original/program.js` without executing it. I then decoded the string-table references in `solve`, mapped the arithmetic helpers to their operators, and folded the hexadecimal constants. This exposed `Math.trunc(Number(input))` and the branch conditions. For example, the constant test `"DSeNB" === "DSeNB"` selects `-5*n + 41` for `-66 <= n < -44`; the final fallback is `2*(n-115)*(n-115) - n + 33`.

The Python port covers scalar inputs, not JavaScript object-to-number coercion or the CLI wrapper.
