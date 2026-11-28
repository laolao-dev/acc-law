The exported `solve` and the CLI both call `projectNestedCacheCfg931kt`
(`original/program.js:645`, `original/program.js:829`, `original/program.js:879`).
It applies `Math.trunc(Number(input))`, then evaluates a twelve-piece function
with breakpoints every 22 from −110 through 110. The pieces are linear,
quadratic, or absolute-value expressions.

The REA application analysis timed out, so I traced the shipped source directly.
The initialized epoch is odd. Input changes the frame seed only in bits 8 and
above, and all the constants XORed into its branch tests are even. Each tested
square is therefore 1 modulo 8, which fixes every threshold and coefficient.
The unconditional cursor update changes bookkeeping, but its return value is
ignored and it does not change the epoch used to select the formulas.
