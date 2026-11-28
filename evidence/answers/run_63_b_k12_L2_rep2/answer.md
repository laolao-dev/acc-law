# What `solve` computes

`solve` is a 12-state machine with a running integer count. It starts at state 0 and count 0, converts its input with JavaScript `String`, and scans left to right. Each lowercase `a`, `b`, or `c` selects a next state and a signed count change based on the current state. All other characters leave both values unchanged. For example, `abc` follows `0 → 1 → 3 → 2` with changes `+1, 0, −1`, returning `{"state": 2, "count": 0}`.

## Evidence

- `original/program.js:1012` exports `flushTransientProviderR82` as `solve`. Its body at `original/program.js:645` initializes the two local values, switches on the current state, and returns those values. The preceding ring-buffer bookkeeping mutates internal data but does not feed either returned value.
- The REA application scan timed out. Direct source inspection recovered the transition table, and a Node VM comparison matched the Python port on 57 inputs covering all 36 transitions, ignored characters from every state, and representative non-string inputs.
- The Python port reproduces the returned values for strings and ordinary JSON-like inputs, not JavaScript-specific coercion hooks or internal bookkeeping side effects.
