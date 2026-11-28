# What `solve` computes

`solve` collapses runs of ASCII spaces to one and trims ASCII spaces from both ends. It replaces `->` with `:`, then `<-` with `=`. If the result starts with `[` and ends with `]`, it removes that outer pair and prepends `tag:`. It does not check bracket balance or trim the bracket contents. For example, `  [ a  ->  b <- c ]  ` becomes `tag: a : b = c `.

REA's `analyze_javascript_application` parsed the sole 900-byte JavaScript file without errors or execution. In `original/program.js`, the `prevSpace` loop and two edge checks establish the space rule; the chained `split`/`join` calls establish replacement order (`<->` becomes `<:`); and the final conditional establishes the tag rule.

The Python function matches the CLI's string input and returns the result directly, without JSON encoding. Unlike the JavaScript export, it does not coerce non-string values with `String(text)`.
