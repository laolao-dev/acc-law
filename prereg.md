# Gate 1 Kill Test Pre-Registration (`acc-law`)

- **Project**: AI Comprehension Cost Law (`acc-law`)
- **Phase**: Gate 1 Kill Test
- **Pre-registration Lock Rule**: Committed alone in its dedicated Git commit prior to any container baseline, smoke, or formal model run. This file MUST NOT be modified after that commit.

---

## 1. Hypothesis $H$

Under a fixed isolated coding-agent setup (`@openai/codex@0.171.0` + `rea-agents@6.4.0` inside stripped runtime container `bla-bench:local`, `model = "gpt-6.2-sol"`, `model_reasoning_effort = "low"`, single standardized prompt), the net input-token cost required for an AI agent to comprehend a program and write an equivalent Python implementation is governed primarily by **behavioral complexity ($k$)** rather than **obfuscation strength (`tier`: L0 / L1 / L2)** or **code volume (`bytes`)**.

---

## 2. Experimental Units & Variable Definitions

### 2.1 Programs & Obfuscation Tiers
- **12 self-written Node.js CLI programs** across 3 behavioral specification families and 4 discrete complexity levels $k \in \{1, 3, 6, 12\}$:
  - **Family A (`a_k1`, `a_k3`, `a_k6`, `a_k12`)**: $k$-piecewise integer function over $\mathbb{Z}$ partitioned by $k-1$ ordered integer thresholds, with distinct arithmetic formulas per piece.
  - **Family B (`b_k1`, `b_k3`, `b_k6`, `b_k12`)**: $k$-state irreducible deterministic state machine over event strings (`a`, `b`, `c`), outputting final `{ state, count }`.
  - **Family C (`c_k1`, `c_k3`, `c_k6`, `c_k12`)**: $k$ sequentially applied deterministic ASCII text rewrite rules ($R_1 \dots R_k$).
  - Exclusion constraint: No encryption, packing, or `eval`/encoded-string decoding may be used to construct $k$ in L0 programs.
- **3 obfuscation tiers**:
  - **L0 (`tier = 0`)**: Unobfuscated source (`programs/<id>.js`).
  - **L1 (`tier = 1`)**: `javascript-obfuscator` highest preset (`optionsPreset: "high-obfuscation"`, `target: "node"`, `debugProtectionInterval: 0` so Node CLI exits cleanly, fixed version & seed).
  - **L2 (`tier = 2`)**: BLA hardening (`qybaihe/bla` v3.6.0 commit `8dcf9858f5c931e26c4d3526b29c8e10a97ec17f`, `defend --intensity bankrupt` with fixed seed).
- **Pre-run variant equivalence gate**: Every L1 and L2 variant must match L0 output across $\ge 200$ deterministic boundary + pseudo-random inputs (`220` cases per program). Any non-equivalent variant is excluded prior to formal runs and logged with its failure reason.

### 2.2 Run Protocol, Randomization & Stopping Rules
- **Empty-load baseline**: $3$ runs on `bla-bench:local` using `prompt-baseline.txt`. Let $B_{\text{med}} = \text{median}(T_{\text{in, base}, 1}, T_{\text{in, base}, 2}, T_{\text{in, base}, 3})$.
- **E2E smoke**: $1$ run of `a_k1` at `L0` verifying container isolation (`STATUS: CLEAN`), token metering, and `220/220` equivalence checking before starting the formal schedule (smoke run is excluded from the 72-run formal dataset, but its input tokens count toward the global budget cap).
- **Formal schedule**: Up to $12 \times 3 \times 2 = 72$ runs (2 replicates per valid `(program, tier)` cell). The complete formal run list is shuffled once via standard Fisher-Yates (`random.Random(20261128).shuffle`) before execution and run sequentially in that exact order.
- **Blindness inside container**: Every target is mounted at the identical working path `/bench/targets/target/original/program.js` so paths and filenames reveal neither family, $k$, nor tier.
- **Per-run timeout**: `900` seconds wall-clock limit; timed-out runs are recorded with `timed_out = True` and never retried.
- **Hard budget cap**: Cumulative metered `input_tokens` across all model runs (3 baselines + 1 smoke + formal runs) is checked after every run; execution stops immediately once `cumulative_input_tokens >= 25_000_000` (or when all scheduled runs finish).

### 2.3 Measured Variables per Formal Run $i$
- $T_{\text{in}, i}$ (`input_tokens`): Sum of `usage.input_tokens` across all `turn.completed` events in run $i$.
- `cached_input_tokens`, `output_tokens`: Sum of `usage.cached_input_tokens` and `usage.output_tokens` across `turn.completed` events.
- $T_{\text{net}, i}$ (`net_input_tokens`):
  $$T_{\text{net}, i} = T_{\text{in}, i} - B_{\text{med}}$$
- $k_i \in \{1, 3, 6, 12\}$: Behavioral complexity parameter of the underlying program.
- $\text{tier}_i \in \{0, 1, 2\}$: Ordinal obfuscation tier (`L0 = 0`, `L1 = 1`, `L2 = 2`).
- $\text{bytes}_i$: Exact UTF-8 file size in bytes of the tested artifact (`./original/program.js`).
- $\text{cc}_i$ (`cyclomatic_complexity`): AST-based McCabe cyclomatic complexity ($1 +$ decision points: `IfStatement`, `ConditionalExpression`, non-default `SwitchCase`, `For*Statement`, `WhileStatement`, `DoWhileStatement`, `LogicalExpression`, `CatchClause`) of the tested artifact.
- Execution & correctness metadata: `elapsed_sec`, `exit_code`, `timed_out`, `tool_calls` (total MCP + shell command executions), `executed_program` (boolean: whether the agent dynamically executed `./original/program.js`), and `equiv_passed` (`220/220` output match against L0 in isolated `--network none` verifier container).
- **Primary analysis inclusion filter**: All executed formal runs with `valid == True` (exit code `0`, not timed out, no infrastructure/approval failure), `completed >= 1`, and $T_{\text{net}, i} > 0$. (Sensitivity checks on all runs with $T_{\text{net}, i} > 0$ and on `equiv_passed == True` runs are reported alongside without changing the primary decision rule.)

---

## 3. Pre-Registered Statistical Analysis

1. **Four Spearman Rank Correlations ($\rho$)**:
   Using midrank tie handling and two-sided $p$-values over the primary analysis set:
   - $\rho(T_{\text{net}}, k)$
   - $\rho(T_{\text{net}}, \text{tier})$
   - $\rho(T_{\text{net}}, \text{bytes})$
   - $\rho(T_{\text{net}}, \text{cc})$

2. **Standardized Ordinary Least Squares (OLS) Regression**:
   Model specification:
   $$\ln(T_{\text{net}}) \sim \ln(k) + \text{tier} + \ln(\text{bytes})$$
   - Define $Y = \ln(T_{\text{net}})$, $X_1 = \ln(k)$, $X_2 = \text{tier}$, $X_3 = \ln(\text{bytes})$ (natural logarithms).
   - Standardize $Y$ and each predictor $X_j$ ($j \in \{1, 2, 3\}$) to sample $z$-scores using sample mean and unbiased sample standard deviation (`ddof = 1`):
     $$y^* = \frac{Y - \bar{Y}}{s_Y}, \qquad x_j^* = \frac{X_j - \bar{X}_j}{s_{X_j}}$$
   - Fit OLS with an intercept: $y^* = \beta_0 + \beta_{\log k} x_1^* + \beta_{\text{tier}} x_2^* + \beta_{\log \text{bytes}} x_3^* + \varepsilon$ with residual degrees of freedom $\text{df} = n - 4$.
   - Compute standard OLS covariance $\widehat{\text{Cov}}(\hat{\beta}) = \hat{\sigma}^2 (X_{\text{design}}^{\top} X_{\text{design}})^{-1}$ where $\hat{\sigma}^2 = \frac{1}{n - 4}\sum_{i=1}^n \hat{\varepsilon}_i^2$, standard errors $\text{SE}(\hat{\beta}_j)$, and two-sided 95% confidence intervals:
     $$\text{CI}_{95\%}(\hat{\beta}_j) = \left[\hat{\beta}_j - t_{0.975,\, n-4}\,\text{SE}(\hat{\beta}_j),\; \hat{\beta}_j + t_{0.975,\, n-4}\,\text{SE}(\hat{\beta}_j)\right]$$

3. **Required Plots**:
   - **Plot 1 (`evidence/boxplot_by_k.png`)**: Grouped boxplots of $T_{\text{net}}$ by $k \in \{1, 3, 6, 12\}$, colored by obfuscation tier (`L0`, `L1`, `L2`).
   - **Plot 2 (`evidence/multiplier_by_k.png`)**: At each fixed $k \in \{1, 3, 6, 12\}$, net-token multipliers of each tier relative to the median L0 net input tokens at the same $k$:
     $$M(k, L) = \frac{\text{median}_{i:\, k_i=k,\, \text{tier}_i=L}(T_{\text{net}, i})}{\text{median}_{i:\, k_i=k,\, \text{tier}_i=0}(T_{\text{net}, i})}$$

---

## 4. Decision Rule (Item 7)

Let $\hat{\beta}_{\log k}$ with $\text{CI}_{95\%}(\hat{\beta}_{\log k}) = [L_{\log k}, U_{\log k}]$ and $\hat{\beta}_{\text{tier}}$ with $\text{CI}_{95\%}(\hat{\beta}_{\text{tier}}) = [L_{\text{tier}}, U_{\text{tier}}]$ denote the standardized OLS coefficients and their 95% confidence intervals from Section 3.2:

1. **PASS**:
   $$\hat{\beta}_{\log k} > \hat{\beta}_{\text{tier}} \quad \text{and} \quad L_{\log k} > U_{\text{tier}}$$
   (i.e., the standardized coefficient of $\ln(k)$ exceeds that of `tier`, and their 95% confidence intervals do not overlap).

2. **KILL**:
   $$\hat{\beta}_{\text{tier}} \ge \hat{\beta}_{\log k}$$

3. **INCONCLUSIVE**:
   All remaining cases (specifically, $\hat{\beta}_{\log k} > \hat{\beta}_{\text{tier}}$ with overlapping 95% confidence intervals, $L_{\log k} \le U_{\text{tier}}$).
   - **Required additional sample size calculation when `INCONCLUSIVE`**:
     Given observed positive gap $\Delta = \hat{\beta}_{\log k} - \hat{\beta}_{\text{tier}} > 0$ and scaled marginal SE sum $c = \sqrt{n}\cdot\left(\text{SE}(\hat{\beta}_{\log k}) + \text{SE}(\hat{\beta}_{\text{tier}})\right)$, find the smallest integer $n_{\text{req}} > n$ satisfying
     $$t_{0.975,\, n_{\text{req}} - 4} \cdot \frac{c}{\sqrt{n_{\text{req}}}} < \Delta$$
     and report $\Delta n = n_{\text{req}} - n$ additional runs required for non-overlapping 95% CIs at the observed effect size and design covariance.
