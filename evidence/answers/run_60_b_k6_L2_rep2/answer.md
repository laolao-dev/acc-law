# What `solve` computes

The CLI (`original/program.js:890`) and CommonJS export (`original/program.js:940`) both call `deriveDeferredCacheSpec371z3`. Its switch (`original/program.js:645`) is a six-state machine: it starts with state and count both zero, then each lowercase `a`, `b`, or `c` changes the state and adds a signed, state-dependent amount to the count. All other characters are ignored. It returns both values, for example `abc` → `{"state": 2, "count": 0}`.

The ring-buffer update before the loop does not feed the returned values. The seed's low bit is forced to one by its initializer and preserved by the input-dependent XOR, so the square-modulo-eight guard for the additional setup path cannot pass.

REA's JavaScript application analysis timed out. I recovered the transition table from the shipped source and compared the Python port with the original Node export.
