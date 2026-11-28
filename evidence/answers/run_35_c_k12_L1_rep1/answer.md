# What `solve` computes

`solve` turns its argument into a string and applies a fixed sequence of text rewrites:

1. Collapse and trim literal spaces, replace `->` with `:` and `<-` with `=`, and turn enclosing `[...]` into a `tag:` prefix.
2. Replace ASCII decimal tokens with `#` plus their digits stripped of leading zeros (keeping one `0` for all-zero tokens). Cap runs of identical lowercase ASCII letters at two, then swap the exact space-delimited tokens `true` and `yes`.
3. Remove all `!` and append ` [bang]` once if any were present. Reverse the part of each `~` token after the tilde, collapse slash runs, and lowercase ASCII letters after the first `@` in each token.
4. Repeatedly remove `()`, trim literal spaces, and return `<empty>` if nothing remains. Results longer than 48 UTF-16 code units become the first 45 units plus `...`.

REA's `analyze_javascript_application` parsed the one JavaScript file (evidence `ev_a598c9dddd0a1e0523b3850130c1f1a72cd592fa431b24026a6ff834c4bcd593`), but its static graph did not resolve the obfuscated behavior. I decoded the `_0x4b42` string-table lookups and traced assignments to `_0x36dbe7`, from `String(raw)` through the final return. The decoded CommonJS export and CLI both identify `solve` as the entry point. The Python port reproduces its return value, not the surrounding anti-debugging or console changes.
