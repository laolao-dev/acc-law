# What `solve` computes

`solve` collapses each run of ASCII spaces (`U+0020`) to one space and removes spaces at both ends. Tabs, newlines, non-breaking spaces, and all other characters are preserved.

REA’s static JavaScript analysis parsed `original/program.js` without errors or execution. In the source, lines 8–19 append a space only when `prevSpace` is false and reset the flag on every non-space character. Lines 20–25 remove the leading and trailing spaces after collapsing, and line 28 returns the result.

The Python port accepts strings, matching the JavaScript CLI input. The exported JavaScript function also accepts non-string values via `String(text)` on line 4; the Python port does not emulate that coercion.
