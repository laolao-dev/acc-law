# What `solve` computes

`solve` converts its input to a string and runs a 12-state machine. It starts at state 0 with count 0. Each lowercase `a`, `b`, or `c` selects a next state and a signed count adjustment based on the current state. Everything else is ignored. It returns the final `state` and `count`, not a character tally.

REA's `analyze_javascript_application` parsed the artifact without executing it and reported unresolved obfuscated relationships. Resolving the string lookups exposed the `String` conversion, the per-character switch on `_0x314edf`, and the return fields populated from `_0x314edf` and `_0x1ea894`.

I reached each of the 12 states with a short prefix and appended `a`, `b`, `c`, and `X` to verify the transitions, count changes, and ignored-character behavior against the original. For example, `abc` follows `0 → 1 → 3 → 2` with count changes `+1, 0, −1`, returning `{"state": 2, "count": 0}`.
