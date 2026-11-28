# What `solve` computes

`original/program.js:879` exports `projectNestedCacheCfg931kt` as `solve`. It converts the input with `Math.trunc(Number(input))`, then evaluates one of 12 linear, absolute-value, or quadratic formulas. The strict cutoffs are −110, −88, −66, −44, −22, 0, 22, 44, 66, 88, and 110.

The corpus digest evaluates to `461432992`, and the seed expression at line 491 has low three bits `7`. The input-dependent XOR at line 646 starts at bit 8, so it cannot change those bits. Every mask in the export's squared `Math.imul(...) & 7` predicates is divisible by four, so the predicates' left sides all reduce to `1`. Evaluating the selected constants with JavaScript's signed 32-bit arithmetic exposes the cutoffs and formulas. The ring-buffer call's result is discarded, and the second helper-call branch is not taken.

REA's JavaScript application analysis timed out without returning evidence. The reconstruction used the local source and was checked against the Node export on 1,613 inputs, including every cutoff, fractions, numeric strings, and non-finite cases. The Python port covers primitive inputs; it does not emulate JavaScript object coercion hooks or internal ring-buffer state.
