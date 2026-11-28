# What `solve` computes

`solve(events)` starts at state 0 with count 0 and scans `String(events)`
left to right. Each lowercase `a`, `b`, or `c` selects a transition from the
current state and adds its signed weight to the count. Other characters do
nothing. The result is the final state and total weight, not an event tally.

REA's static JavaScript analysis parsed the artifact without executing it
(retained evidence `ev_cd3144883a20c25078e21a9a60669867aff7cd450b78185694fdbf19a5985900`).
The CLI wrapper at `original/program.js:101` calls `solve`, also exported at
`original/program.js:107`. The six switch cases in `original/program.js:9`
supply the transition table. For example, `abc` takes states 0 → 1 → 3 → 2
with weights +1, 0, and −1, returning `{"state": 2, "count": 0}`.

The Python port handles strings and ordinary JSON-like inputs, not JavaScript
objects with custom coercion hooks.
