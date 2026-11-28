# What `solve` computes

`solve` rewrites a text string in a fixed order; it does not repeatedly apply the whole pipeline.

1. Collapse and trim literal ASCII spaces, replace `->` with `:` and then `<-` with `=`, and turn enclosing `[...]` into a `tag:` prefix.
2. Prefix digit-only tokens with `#` and remove leading zeros (keeping one zero if needed). Cap runs of identical ASCII lowercase letters at two, then swap the exact tokens `true` and `yes`.
3. Remove every `!` and append ` [bang]` once if any were present. Reverse each `~` token's suffix, collapse slash runs, and lowercase ASCII capitals after the first `@` in each token.
4. Repeatedly remove `()`, trim ASCII spaces again, and return `<empty>` if nothing remains. If more than 48 UTF-16 code units remain, keep the first 45 and append `...`.

REA's static application analysis parsed one JavaScript file with no parse failures (evidence `ev_f06ea39bf2a4ee3e6c5b053775584a536cc70f8328925407de154a7504325b2d`). The source at `original/program.js:3` contains the rewrite pipeline. The CLI at `original/program.js:141` calls `solve` directly on its first argument and JSON-encodes the result; the export at `original/program.js:147` exposes the same function. The later helpers are not called by `solve`. The Python port preserves UTF-16 indexing for reversal and truncation.
