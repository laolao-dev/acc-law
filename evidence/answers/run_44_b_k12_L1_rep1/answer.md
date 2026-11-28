# What `solve` computes

`solve` converts its input to a string and scans it left to right with a 12-state machine. The state and count both start at zero. Each lowercase `a`, `b`, or `c` selects a next state and a signed count adjustment based on the current state. Other characters change neither. The result contains the final `state` and `count`.

REA's JavaScript source recovery reported that its Wakaru backend was unavailable. I decoded the artifact's string lookups locally and traced the switch on `_0x314edf` (state), the updates to `_0x1ea894` (count), and the assignments to the returned object. I then called the original export with a prefix reaching each state and appended each of `a`, `b`, `c`, and `?` to verify its next state and count delta. For example, `a` gives state 1 and count 1, while `ab` gives state 3 and count 1: `b` changes state without changing the count in that case.
