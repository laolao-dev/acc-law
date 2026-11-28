`solve` normalizes text. `answer.py` reproduces it for strings, the input
type supplied by the JavaScript CLI. The exported JS function first coerces
its argument with `String(...)`.

REA's `analyze_javascript_application` parsed `original/program.js` without
executing it (parent evidence ID `ev_b1c0e24badd9e8b75c1283895a2adf91c8be2936c26bff2e6bef726c34cd5ba2`).
The static graph left dynamic lookups unresolved. Decoding the string table
and tracing the live branches after `String(...)` revealed these passes:

1. Collapse runs of ASCII spaces and trim ASCII spaces at both ends.
2. Replace `->` with `:` and then `<-` with `=`. If the whole string is
   enclosed in square brackets, remove the outer pair and prepend `tag:`.
3. For each space-delimited token containing only ASCII digits (character
   codes 48–57), strip leading zeros and prepend `#`; all zeros become `#0`.
4. Cap runs of the same ASCII lowercase letter (codes 97–122) at two.
5. Swap exact space-delimited tokens `true` and `yes`.

For example, `  [000  007 TRUE true yes aaaa -> <-]  ` returns
`tag:000 #7 TRUE yes true aa : =`. The first `000` is not a digit-only token
because the `tag:` prefix is added before the numeric pass.
