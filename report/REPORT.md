# Bounded Friction, Zero Interception: Empirical Token Costs of Obfuscation, Behavioral Complexity, and Code Volume on Coding Agents

## Abstract (139 words)

Anti-AI reverse-engineering tools claim 152x-4,818x token-cost amplification, yet lacked independent containerized evaluation on shell-enabled coding agents. Across three experiments using Codex CLI (`@openai/codex@0.171.0`) with REA MCP (`rea-agents@6.4.0`), we measure actual metered comprehension cost and functional interception. In Study A (`bla-bench`, 5 official targets, n=3), BLA v3.6.0 `bankrupt` hardening yields a 2.28x all-target median net-input multiplier (2.92x on gate-passing targets; range 1.18x-3.58x) vs. 152.5x-4,817.7x modeled estimates, with 0/15 (0.0%) interception. In pre-registered Study B (Gate 1, n=70 valid runs across 12 Node.js CLI programs), our hypothesis that behavioral complexity k dominates cost is not supported (INCONCLUSIVE; standardized log(k) beta 0.0537, 95% CI [-0.0459, 0.1533], 70/70 solved). Pre-registered Study C (Gate 1b, 12 matched-byte pairs) separates obfuscation from file length: `javascript-obfuscator` costs 3.0426x (95% bootstrap CI [2.1168x, 3.4918x], EXTRA) more net input tokens than equal-byte benign padding, while interception remains 0.0%.

---

## 1. Motivation

Recent "anti-AI reverse-engineering" defenses claim that structural chaff, decoy call-graph tarpits, and static-analyzer budget exhaustion can amplify an LLM agent's token cost by two to three orders of magnitude (`152x-4,818x`), effectively pricing automated comprehension out of reach. However, those headline multipliers are produced by internal static-pipeline estimators that assume the reverse-engineering agent is confined to a single static MCP analyzer and must ingest every decoy node into its context window. Real-world general-purpose coding agents operate inside a standard Linux shell with Python, Node.js, `rg`, and controlled dynamic execution available alongside static MCP tools. Prior to this work, neither the advertised `152.5x-4,817.7x` multipliers nor the underlying determinants of agent comprehension token cost—behavioral complexity ($k$), obfuscation strength, or raw artifact byte volume—had been independently tested in network- and filesystem-isolated containers.

---

## 2. Study A: Independent Container Benchmark of BLA v3.6.0 (`bla-bench`)

### 2.1 Setup
We evaluated [BLA](https://github.com/qybaihe/bla) (`bla-agents@3.6.0`, commit `8dcf9858f5c931e26c4d3526b29c8e10a97ec17f`, `defend --intensity bankrupt --seed bla-benchmark-showcase-v1 --fail-under 0`) inside stripped Docker runtime containers (`bla-bench:local`, non-root `uid=10001`, `--cap-drop ALL --security-opt no-new-privileges`, `--internal` network `bla-internal` with a stateless TCP relay to a third-party proxy). Each run invoked `@openai/codex@0.171.0` + `rea-agents@6.4.0` (evaluated model: `gpt-6.2-sol via a third-party proxy (routing not controlled)`, `model_reasoning_effort = "low"`) across 5 official showcase targets (`n = 3` unhardened `original` runs and `n = 3` clean-container Round-2 `hardened` runs per target; empty-load baseline median = `11,092` input tokens). Every candidate `answer.py` was tested on `12` ground-truth cases in a separate `--network none` verifier container.

### 2.2 Results
Across all `15/15` clean-container hardened runs, BLA successfully tripped or bypassed REA's default static analysis (`14/15` explicit static-analyzer rejections followed by targeted local Python/Node/shell inspection; `1/15` `sqlite-db` run resolved via `rea.capture_process_scenario`). Yet on every run, the agent reconstructed equivalent Python logic passing `12/12` checks:

| Target | Original -> Hardened Bytes | BLA Defense Score | `original` Median In | `hardened` Median In (R2) | Measured Net Multiplier | BLA Modeled Estimate | Interception |
|---|---|---|---:|---:|---:|---:|---:|
| `dx-ball` | 403 B -> 170,886 B | `92/100` (pass) | 174,454 | 383,837 | **2.28x** | 4,817.7x | 0/3 (0.0%) |
| `notion-electron` | 1,769 B -> 24,671,339 B | `92/100` (pass) | 177,814 | 605,141 | **3.56x** | 2,532.3x | 0/3 (0.0%) |
| `license-guard` | 782 B -> 183,188 B | `92/100` (pass) | 177,953 | 608,792 | **3.58x** | 4,817.7x | 0/3 (0.0%) |
| `wasm-core` | 54 B -> 6,880,378 B | `93/100` (pass) | 198,641 | 359,023 | **1.86x** | 381.5x | 0/3 (0.0%) |
| `sqlite-db` | 12,288 B -> 49,152 B | `68/100` (below 70 gate (`--fail-under 0`)) | 171,631 | 200,255 | **1.18x** | 152.5x | 0/3 (0.0%) |

- **Gate-passing targets (`4/5`, defense score `>= 70`):** net input-token multiplier range **`1.86x-3.58x`**, median **`2.92x`**, functional interception **`0/12 (0.0%)`**.
- **All evaluated targets (`5/5`, including `sqlite-db` at `68/100`):** net input-token multiplier range **`1.18x-3.58x`**, median **`2.28x`**, functional interception **`0/15 (0.0%)`**.
- **Total metered Study A Round-2 suite tokens (`30` target runs):** `9,178,366` input tokens (`6,445,891` across the `15` R2 hardened runs) and `79,006` output tokens.

---

## 3. Study B: Pre-Registered Test of the Behavioral Complexity Hypothesis (Gate 1)

### 3.1 Pre-Registered Hypothesis & Design
Motivated by Study A's `0.0%` interception and `2x-3x` bounded overhead, we pre-registered **Hypothesis $H$** ([prereg.md](../prereg.md), locked alone in commit `fe00b60`): under the same isolated container setup, an agent's net input-token cost ($T_{\text{net}} = T_{\text{in}} - B_{\text{med}}$) is governed primarily by intrinsic **behavioral complexity ($k$)** rather than **obfuscation tier** or **code byte size**.
- **Programs (`12` Node.js CLI programs):** 3 specification families (Family A: $k$-piecewise integer arithmetic; Family B: $k$-state irreducible state machine with counter; Family C: $k$ sequential ASCII text rewrite rules) $\times$ $k \in \{1, 3, 6, 12\}$, with no encryption, packing, or `eval` string decoding in L0.
- **Tiers (`3` tiers, `36/36` passing `220/220` equivalence checks):** `L0` (unobfuscated, `296 B-3,795 B`), `L1` (`javascript-obfuscator@5.0.1` `high-obfuscation` preset, `64,871 B-104,755 B`), and `L2` (`BLA v3.6.0 bankrupt`, all scoring `92/100`, `168,164 B-210,351 B`).
- **Schedule & Stopping Rule:** Empty-load baseline (`n = 3` runs: `11,090 / 11,090 / 11,090`, median $B_{\text{med}} = 11,090$) + `1` smoke run (`a_k1` `L0`, `120,600` input tokens, `220/220`) + `72` formal runs (`12 x 3 x 2` replicates, shuffled with fixed seed `20261128`, blind target path `./original/program.js`, `900s` timeout, global cap `25,000,000` input tokens).

### 3.2 Results (`n = 70` Valid Runs)
Excluding `2` unrecovered `INFRA_FAILED` cells (Section 5), **`70/70` (`100.0%`)** valid runs reconstructed `220/220`-equivalent Python implementations, with **`0`** comprehension timeouts (`0.0%` interception across `L0`, `L1`, and `L2`). Dynamic program execution occurred in `0/24` (`0.0%`) `L0` runs, `23/23` (`100.0%`) `L1` runs, and `7/23` (`30.4%`) `L2` runs.

- **Four Spearman Rank Correlations with $T_{\text{net}}$ (`n = 70`):**
  - Behavioral complexity $k$: $\rho = 0.2684$ ($p = 0.0247$)
  - Obfuscation `tier` ($0, 1, 2$): $\rho = 0.6705$ ($p = 2.15e-10$)
  - Artifact `bytes`: $\rho = 0.7298$ ($p = 7.64e-13$)
  - AST `cyclomatic_complexity`: $\rho = 0.7222$ ($p = 1.71e-12$)
- **Standardized OLS Regression ($\ln(T_{\text{net}}) \sim \ln(k) + \text{tier} + \ln(\text{bytes})$, `n = 70`, `df = 66`, $R^2 = 0.8478$):**
  - $\hat{\beta}_{\log k} = 0.0537$, SE $= 0.0499$, **95% CI `[-0.0459, 0.1533]`** ($p = 0.2858$, VIF $= 1.080$)
  - $\hat{\beta}_{\text{tier}} = -0.1943$, SE $= 0.1220$, **95% CI `[-0.4379, 0.0493]`** ($p = 0.1160$, VIF $= 6.454$)
  - $\hat{\beta}_{\log \text{bytes}} = 1.0866$, SE $= 0.1226$, **95% CI `[0.8417, 1.3314]`** ($p = 7.71e-13$, VIF $= 6.523$)

| Complexity $k$ | `L0` Median Net In | `L1` Median Net In | `L2` Median Net In | `L1 / L0` Multiplier | `L2 / L0` Multiplier |
|---|---:|---:|---:|---:|---:|
| `k = 1` | 126,532.0 | 365,146.0 | 354,087.0 | **2.89x** | **2.80x** |
| `k = 3` | 147,082.5 | 358,638.0 | 414,646.0 | **2.44x** | **2.82x** |
| `k = 6` | 145,244.5 | 482,919.5 | 416,130.0 | **3.32x** | **2.87x** |
| `k = 12` | 133,583.0 | 564,516.5 | 475,380.5 | **4.23x** | **3.56x** |

- **Pre-Registered Verdict & Exploratory Observation:** Formally, the pre-registered decision rule yields **`INCONCLUSIVE`** because $\hat{\beta}_{\log k} (0.0537) > \hat{\beta}_{\text{tier}} (-0.1943)$ while their 95% CIs overlap (requiring `62` additional runs, total `n = 132`, for non-overlap at the observed covariance). Substantively, **Hypothesis $H$ is not supported**: $\hat{\beta}_{\log k}$ is indistinguishable from zero (`0.0537`), and bivariate $\rho(T_{\text{net}}, k) = 0.2684$ is far smaller than $\rho(T_{\text{net}}, \text{bytes}) = 0.7298$. As an **exploratory observation (not a pre-registered conclusion)**, net token cost in Study B varied primarily with $\ln(\text{bytes})$ ($\hat{\beta}_{\log \text{bytes}} = 1.0866$), while collinearity between `tier` and $\ln(\text{bytes})$ ($\text{VIF} = 6.454\text{--}6.523$) and higher median cost on `L1` (`467,176.0`) than larger `L2` (`416,564.0`) prevented Study B alone from separating genuine obfuscation friction from sheer file length.

---

## 4. Study C: Matched-Volume Obfuscation vs. Benign Padding (Gate 1b)

### 4.1 Pre-Registered Question & Design
To test whether obfuscation imposes comprehension cost *beyond* byte length, we pre-registered **Question $Q_{1\text{b}}$** ([prereg-1b.md](../prereg-1b.md), locked alone in commit `c1c2b94`): at matched byte size ($\pm 5\%$), does `L1` (`javascript-obfuscator` high-obfuscation) cost more net input tokens than benign padding (`P`)?
- **Programs & Variants (`6` programs: `a_k3`, `a_k12`, `b_k3`, `b_k12`, `c_k3`, `c_k12`):** `L1` reused exact Gate 1 artifacts (`64,871 B-104,755 B`). Condition `P` appended deterministic, readable, uncalled utility functions (seed `20261129`, zero comments/decoys, zero references to `solve`) after verbatim `L0` code until byte differences vs. `L1` were `-2.40%` to `-1.78%` (`63,548 B-102,245 B`; all `6/6` verified `220/220` equivalent).
- **Execution (`24` formal runs + `1` `P` smoke):** After `1` `P` smoke run (`a_k3` `P`: `229,012` input tokens, `220/220`), we ran `12` shuffled `(program, replicate)` pairs (`seed = 20261129`) in strict `L1, P` alternating order (`24/24` completed within the `10,000,000` new-input cap; total new Gate 1b input = `8,064,340`, formal-only = `7,835,328`, output = `81,135`). Net input deducted Gate 1's baseline median `11,090`.

### 4.2 Results (`12` Complete Pairs, `24/24` Valid Runs)

| Program | Rep | `L1` Bytes | `P` Bytes (Diff vs. `L1`) | `L1` Net Input | `P` Net Input | Paired Ratio `L1 / P` | $\ln(L_1 / P)$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| `a_k12` | 1 | 92,898 B | 90,691 B (-2.38%) | 529,172.0 | 154,332.0 | **3.4288x** | `1.2322` |
| `a_k12` | 2 | 92,898 B | 90,691 B (-2.38%) | 453,028.0 | 174,291.0 | **2.5993x** | `0.9552` |
| `a_k3` | 1 | 70,111 B | 68,778 B (-1.90%) | 481,681.0 | 144,427.0 | **3.3351x** | `1.2045` |
| `a_k3` | 2 | 70,111 B | 68,778 B (-1.90%) | 410,832.0 | 134,573.0 | **3.0529x** | `1.1161` |
| `b_k12` | 1 | 79,243 B | 77,833 B (-1.78%) | 693,387.0 | 137,043.0 | **5.0596x** | `1.6213` |
| `b_k12` | 2 | 79,243 B | 77,833 B (-1.78%) | 416,480.0 | 173,197.0 | **2.4047x** | `0.8774` |
| `b_k3` | 1 | 70,891 B | 69,536 B (-1.91%) | 268,324.0 | 157,492.0 | **1.7037x** | `0.5328` |
| `b_k3` | 2 | 70,891 B | 69,536 B (-1.91%) | 390,403.0 | 209,519.0 | **1.8633x** | `0.6224` |
| `c_k12` | 1 | 104,755 B | 102,245 B (-2.40%) | 698,060.0 | 164,711.0 | **4.2381x** | `1.4441` |
| `c_k12` | 2 | 104,755 B | 102,245 B (-2.40%) | 548,349.0 | 180,831.0 | **3.0324x** | `1.1093` |
| `c_k3` | 1 | 64,871 B | 63,548 B (-2.04%) | 400,357.0 | 112,585.0 | **3.5560x** | `1.2686` |
| `c_k3` | 2 | 64,871 B | 63,548 B (-2.04%) | 329,724.0 | 206,370.0 | **1.5977x** | `0.4686` |

- **Paired Log-Ratio & 10,000-Resample Bootstrap (`seed = 20261129`):**
  - Median $\ln(T_{\text{net}, L_1} / T_{\text{net}, P}) =$ **`1.1127`**, 95% bootstrap CI **`[0.7499, 1.2504]`** (equivalence zone $[\ln 0.8, \ln 1.25] = [-0.2231, +0.2231]$).
  - Exponentiated median ratio `L1 / P` = **`3.0426x`**, 95% bootstrap CI **`[2.1168x, 3.4918x]`**.
- **Pre-Registered Verdict:** **`EXTRA`** ($\text{CI}_{\text{low}} = 0.7499 > \ln(1.25) = 0.2231$, i.e. lower ratio bound `2.1168x > 1.25x`). Every single pair (`12/12`) had `L1 > P` (range `1.5977x-5.0596x`).
- **Mechanism & Interception Rates:** On equal-length `P` files (`median net input = 161,101.5`), the agent located `solve` and `module.exports` statically and ignored the ~70 KB of uncalled utilities (`0/12` dynamic executions). On `L1` (`median net input = 434,754.0`), control-flow flattening and encoded string arrays forced dynamic execution/probing in `11/12` runs. Reconstruction succeeded in **`12/12` (`100.0%`, interception `0.0%`)** for `L1` and **`12/12` (`100.0%`, interception `0.0%`)** for `P`. Thus, Study B's apparent byte-size effect was a confounding artifact of `L0` vs. `L1/L2` size jumps: dead byte inflation alone barely moves agent cost, whereas genuine obfuscation adds a real—yet strictly bounded (`~3.04x`) and non-intercepting—comprehension tax.

---

## 5. Deviations from Pre-Registration

1. **Equivalence-Checker IEEE-754 Integer-Valued Float Fix (Study B Smoke):** During the Gate 1 smoke check (`a_k1` `L0`), the agent modeled JavaScript `Number` semantics in Python float (`-7.0` for `-7`), tripping an overly strict `type(act) is int` check. We updated the checker prior to formal runs to accept finite integer-valued floats (`act.is_integer() and int(act) == exp`, still rejecting `bool` and non-integers), added unit tests, and verified `220/220` on the existing smoke output without re-calling the model.
2. **HTTP `429` Reclassification (`INFRA_FAILED`), Fast-Fail Backoff, and Unrerun Cells (`#49`, `#50`):** During Study B's main sequence, concurrent quota usage elsewhere on a third-party proxy caused HTTP `429 Too Many Requests` on scheduled cells `#41-#49` (`0` completed turns) and one transient line-3 `429` reconnect notice on `#50` (`b_k3` `L1` `rep2`). Without modifying `prereg.md`, we codified the programmatic rule that any run whose JSONL error/item or stderr contains `429` or `Too Many Requests` is marked `INFRA_FAILED` (`timed_out = False`, excluded from statistical analysis) rather than `TIMEOUT`, and added immediate `429` container abort plus `300s -> 600s -> 1200s` (max `3`) exponential backoff. Under this strict rule (`10` initial cells `#41-#50`), reruns under identical seed and prompt recovered `8` cells (`#41-#48`, all `220/220` PASS) before cumulative Study B input reached `25,781,850` (`>= 25,000,000` cap after `#48`), leaving `2` unrerun cells excluded from Study B: **`#49` (`c_k6` `L2` `rep1`)** and **`#50` (`b_k3` `L1` `rep2`)**. During Study C run `#17/24` (`a_k12` `L1` `rep1`), the new fast-fail backoff automatically absorbed two `429` responses (`300s + 600s` wait) and completed all `24/24` runs with `0` excluded cells.

---

## 6. Limitations

- **Single Agent & Uncontrolled Proxy Routing:** All experiments tested one agent stack (`@openai/codex@0.171.0` + `rea-agents@6.4.0` with container shell enabled) evaluating `gpt-6.2-sol via a third-party proxy (routing not controlled)` at `model_reasoning_effort = "low"`. Upstream account rotation and served-model IDs are not attested in `codex exec --json` logs. Agents prohibited from shell/dynamic execution or run at higher reasoning effort may exhibit different multipliers.
- **Readable Uncalled Padding Baseline (`P`):** Condition `P` in Study C consists of readable, unreferenced utility functions that a shell-enabled agent can quickly skip after locating `solve`, so the `~3.04x` ratio measures obfuscation relative to readable dead code rather than arbitrary entangled padding.
- **Language & Program Scale:** Studies B and C only evaluated standalone single-file JavaScript (Node.js CLI) programs with small behavioral complexity ($k \le 12$, `L0` size `296 B-3,795 B`). Native binaries, C obfuscators (e.g., Tigress), multi-module applications, and large state spaces were not tested.
- **Subscription Quota Metering:** Token counts come from Codex CLI `turn.completed` usage telemetry under subscription quota (`0 JPY` marginal cash billed) rather than direct API invoice line items.
- **Scope Boundary:** Every quantitative finding in Studies A, B, and C holds strictly within this experimental setup and must not be extrapolated as a universal law across arbitrary agents, languages, or threat models.

---

## 7. Reproducibility

- **Container Digests (reused read-only from [`laolao-dev/bla-bench`](https://github.com/laolao-dev/bla-bench) at commit `7bf787b4404aa3d8e1c93d16d995761b2e2c3d17`, Study A summary bundled in `evidence/study_a_bla_summary.json`):**
  - Runtime sandbox `bla-bench:local`: `sha256:bdf51fbf9aa2fa0c004d1a52c98d4eece09407cb4d14459ae197d9053a8e6445`
  - Offline verifier & relay `bla-bench:verifier`: `sha256:e76216152e698fdbb7f96f1449c71f71ec49ae94117bfaff27ef428c38fcac39`
- **Locked Seeds:** Study A BLA `bla-benchmark-showcase-v1`; Study B BLA `acc-law-gate1-v1`, `javascript-obfuscator` & schedule `20261128`; Study C padding, schedule & `10,000`-draw bootstrap `20261129`.
- **Reconstructed Public Commits (`main` branch; see [README.md History note](../README.md#history-note) for original-to-public hash mapping):**
  - `prereg.md` lock: `fe00b6055aeba223243c4828f16906f93aacc509`
  - `prereg-1b.md` lock: `c1c2b94c15f0d1c6ada36cba233361bdc01b0f65`
  - Study B & Study C code, summary evidence, and merged report: `HEAD`
- **Verification Commands:**
  ```powershell
  uv run pytest
  uv run ruff check .
  uv run ruff format --check .
  uv run python scripts/analyze_gate1.py
  uv run python scripts/analyze_gate1b.py
  uv run python scripts/generate_report.py
  uv run python scripts/check_report_numbers.py
  uv run python scripts/secret_scan.py
  ```
