# What `solve` computes

The CLI calls `observeClientForEagerGdc` (`original/program.js:806`), and the module exports that same function as `solve` (`original/program.js:856`). Its final two statements (`original/program.js:651`) compute `3 * Math.trunc(Number(input)) - 7`: coerce to a JavaScript number, truncate toward zero, triple it, then subtract seven.

The unconditional helper mutates an internal ring buffer, but its return is discarded. The initialized epoch is odd, and the input-dependent shift preserves that low bit; the guarded square is therefore 1 modulo 8, so the extra helper branch is skipped. The Python port reproduces the return value for scalar inputs, not the internal mutation.

REA's static application analysis timed out. I traced the local source and checked the export in a Node VM: `5.9 → 8`, `-2.9 → -13`, `"0x10" → 41`, and `"junk" → NaN`.
