# What `solve` computes

`solve` runs a 12-state machine with a running integer count. It starts at state 0 with count 0. Each lowercase `a`, `b`, or `c` selects a next state and a signed count change based on the current state. All other characters leave both values unchanged. The result is `{"state": ..., "count": ...}`. For example, `abc` follows `0 → 1 → 3 → 2` and adds `1 + 0 − 1`, returning `{"state": 2, "count": 0}`.

`original/program.js:1012` exports `flushTransientProviderR82` as `solve`, and the CLI calls the same function at `original/program.js:962`. At `original/program.js:645`, the preliminary ring-buffer call updates separate bookkeeping; its result is discarded. The next guard is false: the initialized seed ends in binary `001`, and the input-dependent XOR leaves those low bits unchanged. The subsequent switch, after `String(input)`, supplies all 36 transitions and returns only the state and count.

REA's JavaScript application analysis timed out without returning a graph. The evidence above comes from the shipped source and a Node VM comparison: the Python function matched all 36 state/symbol pairs, an ignored character in each state, and eight additional inputs.
