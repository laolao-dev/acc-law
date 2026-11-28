# What the entry point computes

`original/program.js:1113` exports `expandSecondaryTreeImpl121mq` as `solve`; the CLI calls it and prints its return value as JSON (`original/program.js:1063`). It normalizes text, not attestation data.

The digest and latch calculation gives a base seed of `3982760465` (`original/program.js:490`). The input only changes bits 8 and above, and the cursor update XORs both latch words with the same mask (`original/program.js:505`), preserving their XOR. Evaluating the inline decoders across all 1,024 possible seeds yielded the same literals each time. REA application analysis timed out, so the reconstruction uses the local source and evaluation of the relevant JavaScript expressions.

In order, `solve` collapses and trims ASCII spaces, changes `->` to `:` and `<-` to `=`, converts outer `[text]` to `tag:text`, prefixes all-digit tokens with `#` after stripping leading zeros, caps repeated lowercase ASCII letters at two, and swaps the tokens `true` and `yes`. It then removes `!` and appends ` [bang]` once if any were present, reverses the part of each `~` token after the tilde, collapses slash runs, lowercases ASCII letters after the first `@` in each token, repeatedly removes `()`, and trims ASCII spaces again. An empty result becomes `<empty>`; a result longer than 48 UTF-16 code units is cut to 45 and gets `...`.
