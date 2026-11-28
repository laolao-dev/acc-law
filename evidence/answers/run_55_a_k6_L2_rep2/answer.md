`original/program.js:867` exports `solve` as `reconcileActiveEpochMgr736ru`. It applies `Math.trunc(Number(input))` and evaluates a piecewise numeric function with cutoffs at −80, −35, 0, 40, and 85.

The corpus digest is `2338789403`, giving the seed `741144727` (`original/program.js:490`). Input changes the seed only at bit 8 and above, so its low three bits stay `7`. Each predicate squares the seed after XORing a multiple of four, yielding `1` modulo 8. Evaluating the selected `Math.imul` expressions gives the cutoffs and coefficients in `answer.py`. The ring-buffer helper's return value is discarded, and its mutations do not feed the score.

REA's static application analysis timed out; the reconstruction comes from tracing the export and evaluating the digest and constant expressions locally.
