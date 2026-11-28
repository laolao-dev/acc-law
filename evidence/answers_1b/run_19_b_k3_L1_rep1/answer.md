`solve(raw)` converts `raw` to a JavaScript string, then scans it left to right. It starts with state 0 and count 0 and returns `{"state": state, "count": count}`. Only lowercase `a`, `b`, and `c` affect the result.

| Current state | `a` | `b` | `c` |
| --- | --- | --- | --- |
| 0 | (1, +1) | (1, +2) | (2, −1) |
| 1 | (2, +2) | (0, 0) | (0, +2) |
| 2 | (0, +3) | (2, +4) | (1, +4) |

Each cell gives `(next state, count change)`. REA's `analyze_javascript_application` parsed `original/program.js` statically with no parse failures. The source's `String` conversion and three-case `switch` identify the state machine. Calling the exported `solve` with prefixes `""`, `"a"`, and `"c"` reached states 0, 1, and 2; appending each of `a`, `b`, `c`, and `x` confirmed all nine transitions and the ignored-character rule.

The Python version preserves the characters that can affect the scan for ordinary JSON-like inputs; it does not emulate custom JavaScript coercion hooks.
