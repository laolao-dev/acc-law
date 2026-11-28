# What `solve` computes

`solve` removes leading and trailing ASCII spaces (U+0020) and collapses each interior run of ASCII spaces to one. Tabs, newlines, and non-breaking spaces are unchanged.

REA's `analyze_javascript_application` parsed `original/program.js` without executing it. The source first calls `String(text)` (line 4), then uses `prevSpace` to emit only the first literal space in each run (lines 7–18) and removes the single space at either end if present (lines 19–24). The Python function matches the CLI's string inputs; it does not emulate JavaScript's coercion of non-string values.
