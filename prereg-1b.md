# Gate 1b Pre-Registration (`acc-law`)

- **Project**: AI Comprehension Cost Law (`acc-law`)
- **Phase**: Gate 1b — Matched-Volume Obfuscation vs. Benign Padding
- **Pre-registration Lock Rule**: Committed alone in its dedicated Git commit prior to any Gate 1b smoke or formal model run. Neither `prereg.md` nor `prereg-1b.md` may be modified after commit.

---

## 1. Research Question $Q_{1\text{b}}$

At matched code byte volume (within $\pm 5\%$ of `L1` byte size), does `javascript-obfuscator` high-obfuscation (`L1`) cause an AI coding agent to spend more net input tokens comprehending a program than benign, uncalled utility-function padding (`P`)?

---

## 2. Experimental Units & Variable Definitions

### 2.1 Selected Programs (6 Programs)
From the 12 Gate 1 Node.js CLI programs, select $k \in \{3, 12\}$ from each of the 3 specification families:
- **Family A**: `a_k3`, `a_k12`
- **Family B**: `b_k3`, `b_k12`
- **Family C**: `c_k3`, `c_k12`

### 2.2 Two Matched-Volume Conditions (`L1` vs. `P`)
- **`L1` (Obfuscated)**: Reuse the exact Gate 1 `javascript-obfuscator@5.0.1` (`optionsPreset: "high-obfuscation"`, `target: "node"`, `debugProtectionInterval: 0`, `seed: 20261128`) variant files (`variants/L1/<prog_id>.js`) without regeneration, verified by SHA-256 against `evidence/variants_manifest.json`.
- **`P` (Benign Padding)**: Start from the exact L0 source (`programs/<prog_id>.js`) without altering any original line or `module.exports = { solve }`, and append readable, normally named, unreferenced general-purpose utility functions deterministically instantiated from a fixed utility library (seed `20261129`) until:
  $$\frac{|\text{bytes}(P) - \text{bytes}(L_1)|}{\text{bytes}(L_1)} \le 0.05$$
  - Padding constraints: Zero references to `solve` or the target program's domain logic, zero misleading comments, zero honey-tokens or decoys, and zero calls into or out of original logic.
  - Pre-run equivalence gate: Every `P` variant (`variants/P/<prog_id>.js`) must pass all `220/220` deterministic + boundary input and CLI exit checks against L0 before any model run.

### 2.3 Run Protocol, Alternation, Randomization & Budget Cap
- **Container, prompt, isolation & hygiene**: Identical to Gate 1 (`bla-bench:local` stripped runtime container, `--internal` network `bla-internal` + `bla-relay`, blind target mount `/bench/targets/target/original/program.js`, identical prompt `prompts/prompt.txt`, pre-run isolation check `STATUS: CLEAN`, pre-disk chunk-aware `StreamingRedactor`, `429` / `Too Many Requests` fast-fail classified as `INFRA_FAILED` with `5m -> 10m -> 20m` exponential backoff up to 3 retries, `900s` per-run timeout without retry).
- **Smoke check**: Run `1` smoke evaluation on `a_k3` under condition `P` (`smoke_1b_a_k3_P`) prior to the 24 formal runs to confirm token metering and `220/220` offline verifier equivalence (`bla-bench:verifier --network none`). Smoke tokens count toward the Gate 1b budget cap and are excluded from the 24-run formal dataset.
- **Formal schedule (`24` runs)**: $6 \text{ programs} \times \{L_1, P\} \times 2 \text{ replicates} = 24$ runs.
  - Construct the 12 `(prog_id, replicate)` pairs ($\text{replicate} \in \{1, 2\}$), shuffle the 12 pairs once with `random.Random(20261129).shuffle`, and schedule each pair consecutively in strict `L1`, `P` alternating order (`#1: pair_1 L1`, `#2: pair_1 P`, `#3: pair_2 L1`, `#4: pair_2 P`, ..., `#23: pair_12 L1`, `#24: pair_12 P`).
- **Hard budget cap**: Cumulative **new** metered `input_tokens` in Gate 1b (1 smoke + formal runs + any 429 attempts) is capped at **`10,000,000`**. Execution stops immediately once `gate1b_cumulative_input_tokens >= 10_000_000`, reporting `PARTIAL` if fewer than 24 valid runs finish.

---

## 3. Pre-Registered Statistical Analysis

1. **Net Input Tokens**:
   Reuse the Gate 1 empty-load baseline median $B_{\text{med}} = 11{,}090$:
   $$T_{\text{net}} = T_{\text{in}} - 11{,}090$$
   Exclude any `INFRA_FAILED` runs from statistical analysis.

2. **Paired Log-Ratio & Paired Bootstrap 95% Confidence Interval**:
   - Pair observations by `(prog_id, replicate)`. Let $j \in \{1, \dots, m\}$ index all complete pairs where both `L1` and `P` runs are `VALID` with $T_{\text{net}} > 0$ ($m = 12$ under full completion).
   - For each complete pair $j$, compute:
     $$d_j = \ln\!\left(\frac{T_{\text{net}}(j, L_1)}{T_{\text{net}}(j, P)}\right)$$
   - Point estimate: sample median $\hat{\theta} = \text{median}(d_1, \dots, d_m)$ (and corresponding median ratio $\exp(\hat{\theta}) = \text{median}_j(T_{\text{net}}(j, L_1) / T_{\text{net}}(j, P))$ for odd $m$, or $\exp(\hat{\theta})$ in general).
   - **Paired bootstrap**: Draw $B = 10{,}000$ bootstrap samples of size $m$ with replacement from $\{d_1, \dots, d_m\}$ using fixed seed `20261129` (`numpy.random.default_rng(20261129)`). Compute the median $M_b^*$ of each resample $b \in \{1, \dots, 10{,}000\}$, and form the two-sided 95% percentile bootstrap confidence interval:
     $$[\text{CI}_{\text{low}},\, \text{CI}_{\text{high}}] = \left[Q_{0.025}(M^*),\; Q_{0.975}(M^*)\right]$$
     (reported both on the natural-log scale and exponentiated ratio scale $[\exp(\text{CI}_{\text{low}}),\, \exp(\text{CI}_{\text{high}})]$).

3. **Reconstruction Success & Interception Rates**:
   - Report `220/220` equivalence pass rate and interception rate ($1 - \text{pass\_rate}$) separately for `L1` and `P`.

4. **Required Plot**:
   - `evidence/gate1b_paired_comparison.png`: Per-program paired comparison of `L1` vs. `P` net input tokens across all 6 programs (`a_k3`, `a_k12`, `b_k3`, `b_k12`, `c_k3`, `c_k12`) and their paired `L1 / P` ratios.

---

## 4. Decision Rule (Item 5)

Let $[\text{CI}_{\text{low}},\, \text{CI}_{\text{high}}]$ denote the 95% paired bootstrap confidence interval for the median of $\ln(T_{\text{net}, L_1} / T_{\text{net}, P})$, compared against the equivalence bounds $[\ln(0.8),\, \ln(1.25)] \approx [-0.223144,\, +0.223144]$:

1. **`EQUIVALENT`** (obfuscation cost $\approx$ benign padding cost at matched byte volume):
   $$\text{CI}_{\text{low}} \ge \ln(0.8) \quad \text{and} \quad \text{CI}_{\text{high}} \le \ln(1.25)$$
2. **`EXTRA`** (obfuscation imposes extra comprehension cost beyond byte volume):
   $$\text{CI}_{\text{low}} > \ln(1.25)$$
3. **`LESS`** (benign padding costs more than obfuscation):
   $$\text{CI}_{\text{high}} < \ln(0.8)$$
4. **`INCONCLUSIVE`**:
   All remaining cases.
