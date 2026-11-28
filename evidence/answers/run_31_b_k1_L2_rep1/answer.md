# What `solve` computes

`solve(value)` returns `{"state": 0, "count": a + 2*b - c}`, where `a`, `b`, and `c` are the counts of those lowercase letters in JavaScript's `String(value)`. All other characters are ignored. For example, `"abcc"` gives a count of 1 and `"ccc"` gives −3.

`original/program.js:871` exports `deriveFrozenCursorView843q8` as `solve`, and `original/program.js:821` calls the same function for the CLI. In the function at `original/program.js:645`, the initial helper call updates private ring-buffer data, but its return value is discarded. The other helper branch is unreachable: the initialized seed ends in binary `101`, and the input only changes bits 8 and above, so XOR with 44 leaves an odd number whose square is 1 modulo 8, not 0. The loop then applies the three weights and returns the unchanged zero `state`.

REA's static application analysis timed out, so the evidence above comes from the shipped source, not from the embedded source map.
