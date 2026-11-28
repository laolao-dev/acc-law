# What `solve` computes

`original/program.js:867` exports `reconcileActiveEpochMgr736ru` as `solve`. It applies `Math.trunc(Number(input))`, then evaluates six numeric pieces separated by strict cutoffs at −80, −35, 0, 40, and 85. The pieces are linear, absolute-value, quadratic, linear, absolute-value, and quadratic, respectively.

The REA application-graph request timed out, so the evidence comes from the shipped JavaScript. Evaluating the corpus digest and seed initializer (`original/program.js:36` and `original/program.js:490`) gives digest `2338789403` and seed `741144727`. The input-dependent XOR at line 646 changes only bits 8 and above, leaving the low three bits at 7. Each predicate XORs those bits with a multiple of four, so the square is always 1 modulo 8. This fixes the constants in lines 652–663 and skips the optional pair of helper calls. The remaining ring-buffer call's return value is discarded.

`answer.py` reproduces the numeric result for primitive inputs; it does not emulate JavaScript object coercion hooks or ring-buffer side effects.
