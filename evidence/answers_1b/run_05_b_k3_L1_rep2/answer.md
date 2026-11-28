# What `solve` computes

`solve` converts its input with JavaScript `String`, starts at state `0` with count `0`, and scans left to right. Each lowercase `a`, `b`, or `c` selects a next state and adds a state-dependent amount to the count. All other characters are ignored. It returns `{state, count}`.

Each cell is `(next state, count change)`:

| Current state | `a` | `b` | `c` |
| --- | --- | --- | --- |
| 0 | (1, +1) | (1, +2) | (2, −1) |
| 1 | (2, +2) | (0, 0) | (0, +2) |
| 2 | (0, +3) | (2, +4) | (1, +4) |

REA's `analyze_javascript_application` parsed `original/program.js` without executing it. Its summary reported no parse failures but left dynamic semantics unresolved. Direct inspection identified the `String` conversion, three-case switch, and two returned variables. To confirm the active branches, I called the exported `solve` with prefixes `""`, `"a"`, and `"c"` to reach states 0, 1, and 2, then appended each recognized letter and an ignored character. For example, `"abc"` returns `{"state": 2, "count": 0}`.

The Python version preserves string coercion effects for JSON-compatible inputs. Numeric text can be skipped because it contains none of the three recognized lowercase letters.
