`solve(input)` converts its input with JavaScript `String(input)` and returns
`{state: 0, count: #a + 2 × #b − #c}`. Only lowercase `a`, `b`, and `c`
contribute; their order does not matter.

REA's `analyze_javascript_application` parsed the one script but left dynamic
relationships unresolved. Tracing the final loop in `original/program.js`
(near byte 51,000) shows two zero-initialized variables: `_0x335356` never
changes, and `_0x9b42ee` changes by `+1`, `+2`, or `−1` on the three literal
character matches. Running the extracted string decoder and return path
confirmed the keys `state` and `count` and the results for `""`, `"a"`, `"b"`,
`"c"`, and `"Aaabbc!"` (counts `0`, `1`, `2`, `−1`, and `5`).
