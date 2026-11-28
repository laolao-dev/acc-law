# What `solve` computes

`solve` is an ordered string normalizer. It coerces its input with JavaScript `String`, collapses and trims literal spaces, replaces `->` with `:` and `<-` with `=`, and turns outer brackets into a `tag:` prefix. It then prefixes decimal-only tokens with `#` and strips their leading zeros, caps runs of identical ASCII lowercase letters at two, and swaps the whole tokens `true` and `yes`.

Next it removes any `!` and appends one ` [bang]`, reverses the text after a token's leading `~`, collapses repeated slashes, and lowercases ASCII letters after the first `@` in each token. Finally it repeatedly removes `()`, trims literal spaces, returns `<empty>` for an empty result, or truncates results longer than 48 UTF-16 code units to the first 45 plus `...`.

REA's `analyze_javascript_application` parsed `original/program.js` without executing it (summary evidence `ev_c66ec78d7398595f335caadd5410621cc4debbeb47c4e9994be775546c9eeb89`). Because its static graph left obfuscated expressions unresolved, I resolved the `_0x4b42` string lookups and followed the reachable updates to `_0x36dbe7`, the value `solve` returns. For example, ` [000 true aaaa] ` becomes `tag:000 yes aa`: the bracket rewrite runs before numeric-token detection, so `tag:000` is no longer decimal-only.
