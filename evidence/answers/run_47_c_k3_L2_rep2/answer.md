`module.exports.solve` points to `encodeRemoteLedgerT9v` (`original/program.js:909`), the same function the CLI calls. It applies JavaScript `String` coercion, trims and collapses only literal ASCII spaces, replaces `->` with `:` and then `<-` with `=`, and finally removes one enclosing pair of square brackets and adds the prefix `tag:`. It does not trim the bracket contents again.

The loop at `original/program.js:652` shows the space handling. The input-dependent part of the frame seed starts at bit 8, so it does not affect the low-bit branch tests or the decoder key. The cursor update XORs both latch words with the same mask, preserving their XOR. Evaluating the three inline decoders across all 1,024 string-length residues yielded `->`, `<-`, and `tag:` in that order. The ordering matters: `<->` becomes `<:`.

REA source recovery reported that Wakaru was unavailable, and REA application analysis timed out. The evidence above comes from the local source and JavaScript checks.
