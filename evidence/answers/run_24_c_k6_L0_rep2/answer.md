# What `solve` computes

`solve` applies these rewrites in order:

1. Collapse runs of literal ASCII spaces and trim those spaces from both ends.
2. Replace `->` with `:`, then replace `<-` with `=`.
3. If the whole string starts with `[` and ends with `]`, remove that outer pair and prepend `tag:`.
4. Prefix each space-delimited ASCII digit token with `#` and drop its leading zeros, keeping one zero for an all-zero token.
5. Shorten any run of the same ASCII lowercase letter to at most two copies.
6. Swap the exact space-delimited tokens `true` and `yes`.

The REA JavaScript application analyzer parsed `original/program.js` completely and located its CommonJS export at line 97 (evidence `ev_7fdbad1b43b72e507b346febe62ef846fbe2cdad6b1b6df6e306124e25482fe5`). The exported `solve` body shows each pass consuming the previous value of `cur`; the character-code checks restrict digit and lowercase-letter matching to ASCII. The CLI passes an argument string to `solve` and JSON-encodes its return value. The Python function matches the text-input behavior and returns the string directly, without emulating JavaScript's coercion of non-string values.
