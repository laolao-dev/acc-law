# What `solve` computes

`solve` rewrites a string in six passes:

1. Collapse runs of ASCII spaces to one space and trim ASCII spaces from both ends.
2. Replace `->` with `:`, then replace `<-` with `=`.
3. If the whole result starts with `[` and ends with `]`, remove those brackets and prepend `tag:`.
4. For each space-delimited token made entirely of ASCII digits, strip leading zeros and prefix `#`. An all-zero token becomes `#0`.
5. Cap each run of the same ASCII lowercase letter at two.
6. Swap the exact space-delimited tokens `true` and `yes` in one pass.

REA's `analyze_javascript_application` parsed `original/program.js` without errors (evidence `ev_d8307f46b8769cb4a6a843d7845ce2b91185e8e883b37be6de15d32b86ddeed6`). Its semantic coverage was incomplete, so the rewrite order and conditions come from the successive updates to `cur` and the final `return cur` in the source. For example, `  [aaa  0007  true  <-  yes]  ` returns `tag:aa #7 yes = true`.

The Python function matches string inputs. It does not emulate JavaScript's coercion of non-string arguments or the CLI's JSON output wrapper.
