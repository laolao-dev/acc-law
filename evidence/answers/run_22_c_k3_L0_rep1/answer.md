`solve` collapses runs of ASCII spaces and trims them from both ends, leaving
 tabs and newlines alone. It then replaces every `->` with `:` before replacing
 every `<-` with `=`. If the result starts with `[` and ends with `]`, it removes
 that outer pair and prefixes `tag:`. For example, `  [a  ->  b <- c]  ` becomes
 `tag:a : b = c`.

REA's `analyze_javascript_application` statically parsed the single JavaScript
file with no parse failures. The loop, chained `split`/`join` calls, and final
bracket check in `original/program.js` establish the operation order. The Python
function matches the CLI's string-input path and returns the text itself,
not its JSON encoding. It does not emulate JavaScript's `String` coercion for
non-string arguments.
