# What `solve` computes

`solve` is an ordered text normalizer. The CLI passes its first argument (or an empty string) and prints the JSON-encoded result. The Python port targets string inputs, not JavaScript's `String()` coercion of arbitrary objects.

1. Collapse and trim literal spaces, replace `->` with `:` and then `<-` with `=`, and replace enclosing brackets with a `tag:` prefix.
2. Prefix space-delimited ASCII digit tokens with `#` and strip leading zeros (keeping one zero for all-zero tokens). Cap runs of identical lowercase ASCII letters at two, then swap the exact tokens `true` and `yes`.
3. If any `!` appears, remove every `!` and append ` [bang]` once. Reverse each `~`-prefixed token after the `~`, collapse slash runs, and lowercase ASCII letters after the first `@` in each token.
4. Repeatedly remove `()` until none remain, then trim literal spaces. Return `<empty>` if nothing remains. If the result exceeds 48 UTF-16 code units, keep the first 45 and append `...`. The reversal also works on UTF-16 code units.

**Evidence:** REA's static application analysis parsed the sole JavaScript file without errors (retained evidence `ev_f5d1c3ad9a56e3371b856fa382979267463128535f26c3839a55e87849b0e146`). Because its semantic coverage was incomplete, I followed the assignments to `cur` in `original/program.js` to establish the rewrite order. Both the CommonJS export and the CLI wrapper point to `solve`.
