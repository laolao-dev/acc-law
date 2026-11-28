`solve(events)` runs a 12-state weighted state machine and returns the final
`state` and accumulated `count`. Both start at zero. After `String(events)`
coercion, only lowercase `a`, `b`, and `c` affect the result.

REA's `analyze_javascript_application` parsed the single JavaScript file with
no parse failures (`ev_df0f28b04651123d00242ec72391441ccd6b88b18e3c4a6458a7a311c3a2216e`).
The transition table comes directly from the `switch (state)` in
`original/program.js`: each matching branch assigns the next state and adds or
subtracts a fixed amount. For example, `a` advances cyclically and adds the old
state plus one, so twelve `a`s return to state 0 with count 78. The `b` and `c`
branches use different state-dependent weights, including negative ones.
