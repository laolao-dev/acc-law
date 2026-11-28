# What `solve` computes

It applies an ordered series of text rewrites. It collapses and trims literal spaces, maps `->` to `:` and `<-` to `=`, and rewrites an outer `[body]` as `tag:body`. It marks ASCII decimal tokens with `#` and strips their leading zeroes (keeping one zero if needed), caps runs of identical lowercase ASCII letters at two, and swaps the exact tokens `true` and `yes`.

Next it removes all `!` and appends one ` [bang]` if any were present. It reverses the suffix of each `~` token, collapses slash runs, and lowercases ASCII letters after the first `@` in each token. Finally it repeatedly deletes `()`, trims literal spaces again, returns `<empty>` if nothing remains, and shortens results longer than 48 UTF-16 code units to the first 45 plus `...`. Tokens are split on literal spaces, not general whitespace.

REA's static JavaScript analysis parsed one file with no parse failures (evidence `ev_f5d1c3ad9a56e3371b856fa382979267463128535f26c3839a55e87849b0e146`). The assignments to `cur` in `original/program.js` establish the order; the export and CLI wrapper both point to `solve`. The Python function accepts strings, matching the CLI input domain, and preserves JavaScript's UTF-16 indexing for reversal and truncation. It does not emulate `String(text)` coercion for non-string arguments.
