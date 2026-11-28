# What `solve` computes

`solve(raw)` converts its input with JavaScript `String(raw)`, replaces each run of ASCII spaces (`U+0020`) with one space, and removes leading and trailing ASCII spaces. Tabs, newlines, and nonbreaking spaces are preserved. For example, `"  a   b\t  c  "` becomes `"a b\t c"`.

REA's static analysis parsed `original/program.js` but left dynamic lookups unresolved. REA source recovery was unavailable because the Wakaru provider was not configured. Decoding the string table separately exposed the final loop: it compares each character to `\x20`, emits a space only on entry to a run, and resets the run flag on any other character. The final `startsWith` and `endsWith` checks remove boundary spaces via `slice(1)` and `slice(0, -1)`. The Python port reproduces the return value, not the console-modifying setup.
