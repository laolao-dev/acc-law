# What `solve` computes

`solve(input)` returns `3 * Math.trunc(Number(input)) - 7`. The CLI defaults to `0` if no argument is supplied, producing `-7`.

REA's static JavaScript analysis parsed `original/program.js` without executing it (evidence `ev_8db16ce87edc14bdefeef09f9a8746d652eabcc779d42ed970a671e4abb07162`). Isolating the string decoder and its table rotation resolves the final expressions in `solve`: `trunc` is the `Math` method, `owXWL` calls `Number`, `mmhfx` multiplies, and `UBuBc` subtracts. The disguised constants simplify to `3` and `7`. The input parameter appears only in the numeric conversion.
