# What `solve` computes

The CommonJS export and CLI both call `solve`. It converts the input with JavaScript `String`, collapses runs of ASCII spaces to one, and strips ASCII spaces from both ends. It then replaces every `->` with `:`, followed by every `<-` with `=`. If the result starts with `[` and ends with `]`, it removes exactly that outer pair and prepends `tag:`. Tabs and newlines are unchanged; spaces just inside the brackets survive after space-run collapse.

REA's `analyze_javascript_application` parsed the single script without errors but did not resolve the obfuscated behavior. `recover_javascript_sources` was unavailable because Wakaru was not configured. Resolving the string-table lookups separately exposed the space loop, the ordered `split`/`join` calls, and the final bracket check. Probes of the original export confirmed that `" [  a  -> b <- c ]  "` becomes `"tag: a : b = c "`, `"a<->b"` becomes `"a<:b"`, and `"[[]]"` becomes `"tag:[]"`.
