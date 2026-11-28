REA's static JavaScript application analysis parsed `original/program.js` as
the only JavaScript file, with no parse failures. The source exports `solve`
and calls it on the first command-line argument (or `""`) before JSON-encoding
the result. `solve` does not call the later helper functions.

The loop in `solve` collapses runs of literal ASCII spaces and trims them at
the ends, leaving tabs and other whitespace alone. The two `split`/`join`
pairs then replace `->` with `:` before replacing `<-` with `=`. Finally, if the
result starts with `[` and ends with `]`, it removes just that outer pair and
prepends `tag:`. For example, `"  [a  -> b <- c]  "` becomes `"tag:a : b = c"`.
`answer.py` implements the string-to-string behavior of `solve`, not the CLI's
JSON wrapper or JavaScript's coercion of non-string values.
