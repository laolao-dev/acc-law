# What `solve` computes

`solve` coerces its input with JavaScript `String`, then rewrites the text in order:

1. Collapse runs of ASCII spaces and trim leading and trailing ASCII spaces, leaving tabs and newlines alone.
2. Replace `->` with `:`, then `<-` with `=`. Replace a surrounding pair of square brackets with the prefix `tag:`.
3. Prefix each space-delimited ASCII digit token with `#` and strip leading zeros, keeping one zero for an all-zero token.
4. Cap consecutive copies of each ASCII lowercase letter at two, then swap the exact space-delimited tokens `yes` and `true`.

REA's `analyze_javascript_application` parsed the artifact without executing it but did not resolve the dynamic lookups. Decoding those lookups exposed the arrow `split`/`join` chain, bracket checks, character-code loops, and final token comparisons. JavaScript probes confirmed the order: `"  [001 -> <- true]  "` returns `"tag:001 : = yes"`, while `"[ 001 ]"` returns `"tag: #1 "` because the digit token is separate from `tag:`.
