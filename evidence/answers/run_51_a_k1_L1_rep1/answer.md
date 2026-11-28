# What `solve` computes

`solve(x)` returns `3 * Math.trunc(Number(x)) - 7`. It truncates toward zero, so `solve(-2.9)` returns `-13`, not `-16`.

REA's `analyze_javascript_application` parsed the single JavaScript file but left dynamic lookups unresolved (parent evidence `ev_8db16ce87edc14bdefeef09f9a8746d652eabcc779d42ed970a671e4abb07162`). Evaluating the string-table decoder in isolation resolved the final lookups to `trunc` and three helpers: `owXWL` calls `Number`, `mmhfx` multiplies, and `UBuBc` subtracts. The two hexadecimal constant expressions reduce to `3` and `7`.

A restricted JavaScript run confirmed `0 → -7`, `2.9 → -1`, `-2.9 → -13`, `"0x10" → 41`, invalid text → `NaN`, and `Infinity → Infinity`. The Python port preserves binary64 arithmetic for primitive inputs; it does not reproduce JavaScript object coercion or the obfuscation scaffolding.
