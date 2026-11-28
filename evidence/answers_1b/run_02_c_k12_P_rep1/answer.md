# What `solve` computes

`solve` is an ordered text normalizer. REA's `analyze_javascript_application` parsed the single JavaScript file without executing it (evidence `ev_e1313c45e839013ed62265eba403740b999729e2cb6fd4f42b0f5fa3005d2435`). The CLI calls `solve` at `original/program.js:143`, and CommonJS exports it at `original/program.js:147`. Tracing its body from `original/program.js:3` shows that it does not call the later helper declarations.

It collapses and trims literal spaces, rewrites `->` to `:` and `<-` to `=`, and replaces enclosing brackets with a `tag:` prefix. It rewrites ASCII digit tokens like `0007` to `#7`, caps identical ASCII lowercase runs at two, and swaps whole tokens `true` and `yes`. If any `!` occurs, it removes all of them and appends ` [bang]`. Next it reverses the suffix of each `~` token, collapses slash runs, lowercases ASCII letters after each token's first `@`, and repeatedly removes `()` pairs. It trims literal spaces again, returns `<empty>` for an empty result, and returns the first 45 UTF-16 code units plus `...` if the result exceeds 48 units.

The Python port matches the CLI's string input domain and preserves JavaScript's UTF-16 code-unit reversal and truncation, even when either operation splits a surrogate pair.
