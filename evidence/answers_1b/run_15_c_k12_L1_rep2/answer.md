# What `solve` computes

`solve` is an ordered string normalizer. The CLI passes it the first argument (or an empty string) and prints the result as JSON. `answer.py` implements the string-input behavior.

1. Collapse runs of literal spaces and trim them. Replace `->` with `:` and `<-` with `=`. If the entire text is enclosed in brackets, replace the outer brackets with a `tag:` prefix.
2. Turn ASCII digit-only tokens into `#` plus the number without leading zeroes (`000` becomes `#0`). Cap runs of identical ASCII lowercase letters at two, then swap whole tokens `true` and `yes`.
3. If any `!` occurs, remove all of them and append ` [bang]`. Reverse the suffix of each `~`-prefixed token, collapse slash runs, and lowercase ASCII letters after the first `@` in each token.
4. Repeatedly remove `()`, then trim literal spaces again. Return `<empty>` if nothing remains; if the result exceeds 48 UTF-16 code units, keep the first 45 and append `...`.

REA's static application analysis parsed the one script without errors but did not resolve the obfuscated semantics. REA source recovery was unavailable, so I decoded the string-table lookups separately and traced the assignments to the variable returned by `solve`. The decoded CLI and export both point to `solve`. For example, `true yes 000 aaa ~ABC@DEF //// (()) !` returns `yes true #0 aa ~FED@cba /   [bang]`. The spaces left by late removals are not collapsed again.
