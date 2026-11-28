`solve` runs a six-state machine with a running score. Starting with state
and count both zero, it uses each `a`, `b`, or `c` and the current state to
choose a next state and a signed increment. Other characters leave both
values unchanged. The return value contains the final `state` and `count`.

REA's `analyze_javascript_application` parsed `original/program.js` without
executing it (one file, no parse failures). The six cases in `solve` give
all 18 transitions used in the Python table. For example, `c` from state 0
goes to state 5 and subtracts 1; `b` from state 5 stays there and subtracts 2.
Thus `solve("cb")` returns `{"state": 5, "count": -3}`.

The Python function matches the JavaScript command-line string input. It does
not emulate JavaScript's `String(events)` coercion for non-string arguments.
