# What `solve` computes

For text input, `solve` collapses runs of ASCII spaces and trims ASCII spaces from both ends. It replaces every `->` with `:`, then every `<-` with `=`. If the result starts with `[` and ends with `]`, it removes that outer pair and adds the prefix `tag:`. For example, `  [a  ->  b <- c]  ` becomes `tag:a : b = c`. Tabs and newlines are preserved.

REA's static application analysis parsed `original/program.js` without executing it (evidence `ev_540a9c36b0fa141ec45dafa3c3ad9c56435b67d48f0f12598ac67f7b4b0a0941`). Lines 3–33 show the literal-space loop, ordered `split`/`join` replacements, and bracket check. Lines 35–41 call `solve` on the first CLI argument and export it; `solve` never calls the later helpers. The port matches the CLI's string-input domain, not JavaScript's `String()` coercion of non-string values passed to the export.
