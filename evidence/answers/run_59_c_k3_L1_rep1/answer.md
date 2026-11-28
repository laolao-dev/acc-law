# What `solve` computes

`solve` converts its input with JavaScript `String`, collapses runs of ASCII spaces to one, and strips ASCII spaces from both ends. It then replaces every `->` with `:` and every `<-` with `=`, in that order. If the result starts with `[` and ends with `]`, it removes that outer pair and prepends `tag:`. It does not trim again inside the brackets.

REA parsed `original/program.js` as inert JavaScript. The CLI block calls `solve(raw)` and JSON-serializes the result. The live return path converts with `String`, scans for literal `\x20`, applies the two substitutions, and tests the outer brackets. Isolated probes confirmed that `"  [ a  ->  b <- c ]  "` becomes `"tag: a : b = c "`, `"[]"` becomes `"tag:"`, and tabs and newlines are preserved.
