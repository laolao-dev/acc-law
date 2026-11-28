# What `solve` computes

`solve` is an ordered text rewriter. It coerces its input to a string, collapses and trims ASCII spaces, replaces `->` with `:` and `<-` with `=`, and turns a surrounding `[ ... ]` into a `tag:` prefix followed by the bracket contents. It rewrites digit-only tokens as `#` followed by the digits without leading zeros (or `#0`), caps runs of identical lowercase ASCII letters at two, and swaps the exact tokens `true` and `yes`.

Next it removes all `!` characters and appends ` [bang]` once if any were present. It reverses the part of each `~`-prefixed token after the tilde, collapses repeated slashes, and lowercases ASCII letters after the first `@` in each token. Finally, it repeatedly removes `()`, trims ASCII spaces, returns `<empty>` for an empty result, and shortens results longer than 48 UTF-16 code units to the first 45 followed by `...`. Tokens are split on literal spaces, not general whitespace.

## Evidence

REA's `analyze_javascript_application` parsed `original/program.js` without errors, but left dynamic lookups unresolved (parent evidence `ev_260e82c2061abed66ecc4b01e54317dee7166d559d30785fea1b5713bddae949`). Resolving the `_0x4b42` string lookups exposed the `solve` export and the ordered mutations of `_0x36dbe7`. The character-code checks for `0`–`9`, `a`–`z`, and `A`–`Z` establish the ASCII boundaries. The Python port matched the original on 123 inputs in fresh Node VM contexts, including mixed rewrites, non-string values, and UTF-16 truncation boundaries.
