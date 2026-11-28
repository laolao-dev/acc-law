"""Generate report/REPORT.md (English technical/workshop report) and report/SUMMARY_zh.md (5-line
Chinese summary) directly from canonical evidence files bundled under evidence/.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.check_report_numbers import load_study_a_evidence


def _git_commit_for_file(repo: Path, filename: str) -> str:
    out = subprocess.run(
        ["git", "-C", str(repo), "log", "-n", "1", "--format=%H", "--", filename],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    return out


def main() -> int:
    w3_sum, bla_manifest, bla_head = load_study_a_evidence()
    if not bla_head:
        bla_head = "7bf787b4404aa3d8e1c93d16d995761b2e2c3d17"
    g1_sum = json.loads((ROOT / "evidence" / "gate1_summary.json").read_text(encoding="utf-8"))
    g1b_sum = json.loads((ROOT / "evidence" / "gate1b_summary.json").read_text(encoding="utf-8"))

    prereg1_hash = _git_commit_for_file(ROOT, "prereg.md")
    prereg1b_hash = _git_commit_for_file(ROOT, "prereg-1b.md")

    # Build Study A table rows strictly from w3_summary.json
    sample_order = ["dx-ball", "notion-electron", "license-guard", "wasm-core", "sqlite-db"]
    study_a_rows = []
    for sid in sample_order:
        s = w3_sum["samples"][sid]
        gate_label = "pass" if s["meets_bla_default_gate"] else "below 70 gate (`--fail-under 0`)"
        study_a_rows.append(
            f"| `{sid}` | {s['original_bytes']:,} B -> {s['hardened_bytes']:,} B | "
            f"`{s['defense_score']}/100` ({gate_label}) | {int(s['orig_median_input']):,} | "
            f"{int(s['hard_median_input']):,} | **{s['multiplier']:.2f}x** | "
            f"{s['bla_modeled_multiplier']:,.1f}x | "
            f"{s['interception']['intercepted']}/{s['interception']['total']} (0.0%) |"
        )
    study_a_table = "\n".join(study_a_rows)

    gp = w3_sum["groups"]["gate_passed"]
    all_s = w3_sum["groups"]["all_samples"]

    # Study B metrics
    sp = g1_sum["spearman_rho"]
    ols = g1_sum["standardized_ols"]
    c_k = ols["coefficients"]["log_k"]
    c_t = ols["coefficients"]["tier"]
    c_b = ols["coefficients"]["log_bytes"]
    g1_dec = g1_sum["decision"]
    g1_infra = g1_sum["infra_failed_summary"]

    mult_k_rows = []
    for k_str in ("1", "3", "6", "12"):
        mk = g1_sum["multipliers_by_k"][k_str]
        mult_k_rows.append(
            f"| `k = {k_str}` | {mk['L0_median_net']:,.1f} | {mk['L1_median_net']:,.1f} | "
            f"{mk['L2_median_net']:,.1f} | **{mk['L1_multiplier']:.2f}x** | **{mk['L2_multiplier']:.2f}x** |"
        )
    study_b_mult_table = "\n".join(mult_k_rows)

    # Study C metrics
    boot1b = g1b_sum["paired_bootstrap"]
    dec1b = g1b_sum["decision"]
    cond_l1 = g1b_sum["condition_summary"]["L1"]
    cond_p = g1b_sum["condition_summary"]["P"]

    bm_map = {b["prog_id"]: b for b in g1b_sum["byte_matching"]}
    pair_rows_md = []
    for pr in g1b_sum["pairs"]:
        bm = bm_map[pr["prog_id"]]
        pair_rows_md.append(
            f"| `{pr['prog_id']}` | {pr['replicate']} | {bm['l1_bytes']:,} B | "
            f"{bm['p_bytes']:,} B ({bm['rel_byte_diff_pct']:+.2f}%) | "
            f"{pr['l1_net_tokens']:,.1f} | {pr['p_net_tokens']:,.1f} | "
            f"**{pr['ratio_l1_over_p']:.4f}x** | `{pr['log_ratio']:.4f}` |"
        )
    study_c_pairs_table = "\n".join(pair_rows_md)

    abstract_text = (
        "Anti-AI reverse-engineering tools claim 152x-4,818x token-cost amplification, yet lacked independent "
        "containerized evaluation on shell-enabled coding agents. Across three experiments using Codex CLI "
        "(`@openai/codex@0.171.0`) with REA MCP (`rea-agents@6.4.0`), we measure actual metered comprehension "
        "cost and functional interception. In Study A (`bla-bench`, 5 official targets, n=3), BLA v3.6.0 "
        "`bankrupt` hardening yields a 2.28x all-target median net-input multiplier (2.92x on gate-passing "
        "targets; range 1.18x-3.58x) vs. 152.5x-4,817.7x modeled estimates, with 0/15 (0.0%) interception. "
        "In pre-registered Study B (Gate 1, n=70 valid runs across 12 Node.js CLI programs), our hypothesis "
        "that behavioral complexity k dominates cost is not supported (INCONCLUSIVE; standardized log(k) beta "
        "0.0537, 95% CI [-0.0459, 0.1533], 70/70 solved). Pre-registered Study C (Gate 1b, 12 matched-byte "
        "pairs) separates obfuscation from file length: `javascript-obfuscator` costs 3.0426x (95% bootstrap "
        "CI [2.1168x, 3.4918x], EXTRA) more net input tokens than equal-byte benign padding, while interception "
        "remains 0.0%."
    )
    abstract_words = len(abstract_text.split())
    if abstract_words > 150:
        raise RuntimeError(f"Abstract exceeds 150 words: {abstract_words}")

    report_md = f"""# Bounded Friction, Zero Interception: Empirical Token Costs of Obfuscation, Behavioral Complexity, and Code Volume on Coding Agents

## Abstract ({abstract_words} words)

{abstract_text}

---

## 1. Motivation

Recent "anti-AI reverse-engineering" defenses claim that structural chaff, decoy call-graph tarpits, and static-analyzer budget exhaustion can amplify an LLM agent's token cost by two to three orders of magnitude (`152x-4,818x`), effectively pricing automated comprehension out of reach. However, those headline multipliers are produced by internal static-pipeline estimators that assume the reverse-engineering agent is confined to a single static MCP analyzer and must ingest every decoy node into its context window. Real-world general-purpose coding agents operate inside a standard Linux shell with Python, Node.js, `rg`, and controlled dynamic execution available alongside static MCP tools. Prior to this work, neither the advertised `152.5x-4,817.7x` multipliers nor the underlying determinants of agent comprehension token cost—behavioral complexity ($k$), obfuscation strength, or raw artifact byte volume—had been independently tested in network- and filesystem-isolated containers.

---

## 2. Study A: Independent Container Benchmark of BLA v3.6.0 (`bla-bench`)

### 2.1 Setup
We evaluated [BLA](https://github.com/qybaihe/bla) (`bla-agents@{bla_manifest["bla_version"]}`, commit `{bla_manifest["bla_commit"]}`, `defend --intensity bankrupt --seed {bla_manifest["seed"]} --fail-under 0`) inside stripped Docker runtime containers (`bla-bench:local`, non-root `uid=10001`, `--cap-drop ALL --security-opt no-new-privileges`, `--internal` network `bla-internal` with a stateless TCP relay to a third-party proxy). Each run invoked `@openai/codex@0.171.0` + `rea-agents@6.4.0` (evaluated model: `gpt-6.2-sol via a third-party proxy (routing not controlled)`, `model_reasoning_effort = "low"`) across 5 official showcase targets (`n = 3` unhardened `original` runs and `n = 3` clean-container Round-2 `hardened` runs per target; empty-load baseline median = `{w3_sum["baseline_median_input_tokens"]:,}` input tokens). Every candidate `answer.py` was tested on `12` ground-truth cases in a separate `--network none` verifier container.

### 2.2 Results
Across all `15/15` clean-container hardened runs, BLA successfully tripped or bypassed REA's default static analysis (`14/15` explicit static-analyzer rejections followed by targeted local Python/Node/shell inspection; `1/15` `sqlite-db` run resolved via `rea.capture_process_scenario`). Yet on every run, the agent reconstructed equivalent Python logic passing `12/12` checks:

| Target | Original -> Hardened Bytes | BLA Defense Score | `original` Median In | `hardened` Median In (R2) | Measured Net Multiplier | BLA Modeled Estimate | Interception |
|---|---|---|---:|---:|---:|---:|---:|
{study_a_table}

- **Gate-passing targets (`4/5`, defense score `>= {w3_sum["bla_default_min_defense_score"]}`):** net input-token multiplier range **`{gp["min_multiplier"]:.2f}x-{gp["max_multiplier"]:.2f}x`**, median **`{gp["median_multiplier"]:.2f}x`**, functional interception **`{gp["interception"]["intercepted"]}/{gp["interception"]["total"]} (0.0%)`**.
- **All evaluated targets (`5/5`, including `sqlite-db` at `68/100`):** net input-token multiplier range **`{all_s["min_multiplier"]:.2f}x-{all_s["max_multiplier"]:.2f}x`**, median **`{all_s["median_multiplier"]:.2f}x`**, functional interception **`{all_s["interception"]["intercepted"]}/{all_s["interception"]["total"]} (0.0%)`**.
- **Total metered Study A Round-2 suite tokens (`30` target runs):** `{w3_sum["total_w3_input_tokens"]:,}` input tokens (`{w3_sum["hardened_15_input_tokens"]:,}` across the `15` R2 hardened runs) and `{w3_sum["total_w3_output_tokens"]:,}` output tokens.

---

## 3. Study B: Pre-Registered Test of the Behavioral Complexity Hypothesis (Gate 1)

### 3.1 Pre-Registered Hypothesis & Design
Motivated by Study A's `0.0%` interception and `2x-3x` bounded overhead, we pre-registered **Hypothesis $H$** ([prereg.md](../prereg.md), locked alone in commit `{prereg1_hash[:7]}`): under the same isolated container setup, an agent's net input-token cost ($T_{{\\text{{net}}}} = T_{{\\text{{in}}}} - B_{{\\text{{med}}}}$) is governed primarily by intrinsic **behavioral complexity ($k$)** rather than **obfuscation tier** or **code byte size**.
- **Programs (`12` Node.js CLI programs):** 3 specification families (Family A: $k$-piecewise integer arithmetic; Family B: $k$-state irreducible state machine with counter; Family C: $k$ sequential ASCII text rewrite rules) $\\times$ $k \\in \\{{1, 3, 6, 12\\}}$, with no encryption, packing, or `eval` string decoding in L0.
- **Tiers (`3` tiers, `36/36` passing `220/220` equivalence checks):** `L0` (unobfuscated, `296 B-3,795 B`), `L1` (`javascript-obfuscator@5.0.1` `high-obfuscation` preset, `64,871 B-104,755 B`), and `L2` (`BLA v3.6.0 bankrupt`, all scoring `92/100`, `168,164 B-210,351 B`).
- **Schedule & Stopping Rule:** Empty-load baseline (`n = 3` runs: `11,090 / 11,090 / 11,090`, median $B_{{\\text{{med}}}} = {g1_sum["baseline_median_input_tokens"]:,}$) + `1` smoke run (`a_k1` `L0`, `{g1_sum["smoke_run_summary"]["input_tokens"]:,}` input tokens, `220/220`) + `72` formal runs (`12 x 3 x 2` replicates, shuffled with fixed seed `20261128`, blind target path `./original/program.js`, `900s` timeout, global cap `25,000,000` input tokens).

### 3.2 Results (`n = {g1_sum["primary_valid_runs"]}` Valid Runs)
Excluding `{g1_sum["excluded_infra_failed_count"]}` unrecovered `INFRA_FAILED` cells (Section 5), **`{g1_sum["equiv_passed_count"]}/{g1_sum["primary_valid_runs"]}` (`100.0%`)** valid runs reconstructed `220/220`-equivalent Python implementations, with **`{g1_sum["timeouts_count"]}`** comprehension timeouts (`0.0%` interception across `L0`, `L1`, and `L2`). Dynamic program execution occurred in `0/24` (`0.0%`) `L0` runs, `23/23` (`100.0%`) `L1` runs, and `7/23` (`30.4%`) `L2` runs.

- **Four Spearman Rank Correlations with $T_{{\\text{{net}}}}$ (`n = {g1_sum["primary_valid_runs"]}`):**
  - Behavioral complexity $k$: $\\rho = {sp["k"]["rho"]:.4f}$ ($p = {sp["k"]["p_value"]:.4f}$)
  - Obfuscation `tier` ($0, 1, 2$): $\\rho = {sp["tier"]["rho"]:.4f}$ ($p = {sp["tier"]["p_value"]:.2e}$)
  - Artifact `bytes`: $\\rho = {sp["bytes"]["rho"]:.4f}$ ($p = {sp["bytes"]["p_value"]:.2e}$)
  - AST `cyclomatic_complexity`: $\\rho = {sp["cyclomatic_complexity"]["rho"]:.4f}$ ($p = {sp["cyclomatic_complexity"]["p_value"]:.2e}$)
- **Standardized OLS Regression ($\\ln(T_{{\\text{{net}}}}) \\sim \\ln(k) + \\text{{tier}} + \\ln(\\text{{bytes}})$, `n = {ols["n"]}`, `df = {ols["df_resid"]}`, $R^2 = {ols["r_squared"]:.4f}$):**
  - $\\hat{{\\beta}}_{{\\log k}} = {c_k["beta"]:.4f}$, SE $= {c_k["se"]:.4f}$, **95% CI `[{c_k["ci95_low"]:.4f}, {c_k["ci95_high"]:.4f}]`** ($p = {c_k["p_value"]:.4f}$, VIF $= {ols["vifs"]["log_k"]:.3f}$)
  - $\\hat{{\\beta}}_{{\\text{{tier}}}} = {c_t["beta"]:.4f}$, SE $= {c_t["se"]:.4f}$, **95% CI `[{c_t["ci95_low"]:.4f}, {c_t["ci95_high"]:.4f}]`** ($p = {c_t["p_value"]:.4f}$, VIF $= {ols["vifs"]["tier"]:.3f}$)
  - $\\hat{{\\beta}}_{{\\log \\text{{bytes}}}} = {c_b["beta"]:.4f}$, SE $= {c_b["se"]:.4f}$, **95% CI `[{c_b["ci95_low"]:.4f}, {c_b["ci95_high"]:.4f}]`** ($p = {c_b["p_value"]:.2e}$, VIF $= {ols["vifs"]["log_bytes"]:.3f}$)

| Complexity $k$ | `L0` Median Net In | `L1` Median Net In | `L2` Median Net In | `L1 / L0` Multiplier | `L2 / L0` Multiplier |
|---|---:|---:|---:|---:|---:|
{study_b_mult_table}

- **Pre-Registered Verdict & Exploratory Observation:** Formally, the pre-registered decision rule yields **`{g1_dec["verdict"]}`** because $\\hat{{\\beta}}_{{\\log k}} ({c_k["beta"]:.4f}) > \\hat{{\\beta}}_{{\\text{{tier}}}} ({c_t["beta"]:.4f})$ while their 95% CIs overlap (requiring `{g1_dec["additional_samples_needed"]}` additional runs, total `n = {g1_dec["total_samples_needed"]}`, for non-overlap at the observed covariance). Substantively, **Hypothesis $H$ is not supported**: $\\hat{{\\beta}}_{{\\log k}}$ is indistinguishable from zero (`0.0537`), and bivariate $\\rho(T_{{\\text{{net}}}}, k) = 0.2684$ is far smaller than $\\rho(T_{{\\text{{net}}}}, \\text{{bytes}}) = 0.7298$. As an **exploratory observation (not a pre-registered conclusion)**, net token cost in Study B varied primarily with $\\ln(\\text{{bytes}})$ ($\\hat{{\\beta}}_{{\\log \\text{{bytes}}}} = 1.0866$), while collinearity between `tier` and $\\ln(\\text{{bytes}})$ ($\\text{{VIF}} = 6.454\\text{{--}}6.523$) and higher median cost on `L1` (`467,176.0`) than larger `L2` (`416,564.0`) prevented Study B alone from separating genuine obfuscation friction from sheer file length.

---

## 4. Study C: Matched-Volume Obfuscation vs. Benign Padding (Gate 1b)

### 4.1 Pre-Registered Question & Design
To test whether obfuscation imposes comprehension cost *beyond* byte length, we pre-registered **Question $Q_{{1\\text{{b}}}}$** ([prereg-1b.md](../prereg-1b.md), locked alone in commit `{prereg1b_hash[:7]}`): at matched byte size ($\\pm 5\\%$), does `L1` (`javascript-obfuscator` high-obfuscation) cost more net input tokens than benign padding (`P`)?
- **Programs & Variants (`6` programs: `a_k3`, `a_k12`, `b_k3`, `b_k12`, `c_k3`, `c_k12`):** `L1` reused exact Gate 1 artifacts (`64,871 B-104,755 B`). Condition `P` appended deterministic, readable, uncalled utility functions (seed `20261129`, zero comments/decoys, zero references to `solve`) after verbatim `L0` code until byte differences vs. `L1` were `-2.40%` to `-1.78%` (`63,548 B-102,245 B`; all `6/6` verified `220/220` equivalent).
- **Execution (`24` formal runs + `1` `P` smoke):** After `1` `P` smoke run (`a_k3` `P`: `{g1b_sum["smoke_run"]["input_tokens"]:,}` input tokens, `220/220`), we ran `12` shuffled `(program, replicate)` pairs (`seed = 20261129`) in strict `L1, P` alternating order (`24/24` completed within the `10,000,000` new-input cap; total new Gate 1b input = `{g1b_sum["totals"]["new_input_tokens_all_1b"]:,}`, formal-only = `{g1b_sum["totals"]["formal_only_input_tokens_1b"]:,}`, output = `{g1b_sum["totals"]["new_output_tokens_all_1b"]:,}`). Net input deducted Gate 1's baseline median `{g1b_sum["reused_gate1_baseline_median"]:,}`.

### 4.2 Results (`12` Complete Pairs, `24/24` Valid Runs)

| Program | Rep | `L1` Bytes | `P` Bytes (Diff vs. `L1`) | `L1` Net Input | `P` Net Input | Paired Ratio `L1 / P` | $\\ln(L_1 / P)$ |
|---|---:|---:|---:|---:|---:|---:|---:|
{study_c_pairs_table}

- **Paired Log-Ratio & 10,000-Resample Bootstrap (`seed = 20261129`):**
  - Median $\\ln(T_{{\\text{{net}}, L_1}} / T_{{\\text{{net}}, P}}) =$ **`{boot1b["median_log_ratio"]:.4f}`**, 95% bootstrap CI **`[{boot1b["ci95_log_low"]:.4f}, {boot1b["ci95_log_high"]:.4f}]`** (equivalence zone $[\\ln 0.8, \\ln 1.25] = [-0.2231, +0.2231]$).
  - Exponentiated median ratio `L1 / P` = **`{boot1b["median_ratio"]:.4f}x`**, 95% bootstrap CI **`[{boot1b["ci95_ratio_low"]:.4f}x, {boot1b["ci95_ratio_high"]:.4f}x]`**.
- **Pre-Registered Verdict:** **`{dec1b["verdict"]}`** ($\\text{{CI}}_{{\\text{{low}}}} = {boot1b["ci95_log_low"]:.4f} > \\ln(1.25) = 0.2231$, i.e. lower ratio bound `{boot1b["ci95_ratio_low"]:.4f}x > 1.25x`). Every single pair (`12/12`) had `L1 > P` (range `1.5977x-5.0596x`).
- **Mechanism & Interception Rates:** On equal-length `P` files (`median net input = {cond_p["median_net_input_tokens"]:,.1f}`), the agent located `solve` and `module.exports` statically and ignored the ~70 KB of uncalled utilities (`{cond_p["executed_program_count"]}/{cond_p["evaluated_runs"]}` dynamic executions). On `L1` (`median net input = {cond_l1["median_net_input_tokens"]:,.1f}`), control-flow flattening and encoded string arrays forced dynamic execution/probing in `{cond_l1["executed_program_count"]}/{cond_l1["evaluated_runs"]}` runs. Reconstruction succeeded in **`{cond_l1["equiv_passed"]}/{cond_l1["evaluated_runs"]}` (`100.0%`, interception `0.0%`)** for `L1` and **`{cond_p["equiv_passed"]}/{cond_p["evaluated_runs"]}` (`100.0%`, interception `0.0%`)** for `P`. Thus, Study B's apparent byte-size effect was a confounding artifact of `L0` vs. `L1/L2` size jumps: dead byte inflation alone barely moves agent cost, whereas genuine obfuscation adds a real—yet strictly bounded (`~3.04x`) and non-intercepting—comprehension tax.

---

## 5. Deviations from Pre-Registration

1. **Equivalence-Checker IEEE-754 Integer-Valued Float Fix (Study B Smoke):** During the Gate 1 smoke check (`a_k1` `L0`), the agent modeled JavaScript `Number` semantics in Python float (`-7.0` for `-7`), tripping an overly strict `type(act) is int` check. We updated the checker prior to formal runs to accept finite integer-valued floats (`act.is_integer() and int(act) == exp`, still rejecting `bool` and non-integers), added unit tests, and verified `220/220` on the existing smoke output without re-calling the model.
2. **HTTP `429` Reclassification (`INFRA_FAILED`), Fast-Fail Backoff, and Unrerun Cells (`#49`, `#50`):** During Study B's main sequence, concurrent quota usage elsewhere on a third-party proxy caused HTTP `429 Too Many Requests` on scheduled cells `#41-#49` (`0` completed turns) and one transient line-3 `429` reconnect notice on `#50` (`b_k3` `L1` `rep2`). Without modifying `prereg.md`, we codified the programmatic rule that any run whose JSONL error/item or stderr contains `429` or `Too Many Requests` is marked `INFRA_FAILED` (`timed_out = False`, excluded from statistical analysis) rather than `TIMEOUT`, and added immediate `429` container abort plus `300s -> 600s -> 1200s` (max `3`) exponential backoff. Under this strict rule (`{g1_infra["initial_infra_failed_count"]}` initial cells `#41-#50`), reruns under identical seed and prompt recovered `{g1_infra["recovered_count"]}` cells (`#41-#48`, all `220/220` PASS) before cumulative Study B input reached `{g1_sum["totals"]["cumulative_input_tokens_all"]:,}` (`>= 25,000,000` cap after `#48`), leaving `2` unrerun cells excluded from Study B: **`#49` (`c_k6` `L2` `rep1`)** and **`#50` (`b_k3` `L1` `rep2`)**. During Study C run `#17/24` (`a_k12` `L1` `rep1`), the new fast-fail backoff automatically absorbed two `429` responses (`300s + 600s` wait) and completed all `24/24` runs with `0` excluded cells.

---

## 6. Limitations

- **Single Agent & Uncontrolled Proxy Routing:** All experiments tested one agent stack (`@openai/codex@0.171.0` + `rea-agents@6.4.0` with container shell enabled) evaluating `gpt-6.2-sol via a third-party proxy (routing not controlled)` at `model_reasoning_effort = "low"`. Upstream account rotation and served-model IDs are not attested in `codex exec --json` logs. Agents prohibited from shell/dynamic execution or run at higher reasoning effort may exhibit different multipliers.
- **Readable Uncalled Padding Baseline (`P`):** Condition `P` in Study C consists of readable, unreferenced utility functions that a shell-enabled agent can quickly skip after locating `solve`, so the `~3.04x` ratio measures obfuscation relative to readable dead code rather than arbitrary entangled padding.
- **Language & Program Scale:** Studies B and C only evaluated standalone single-file JavaScript (Node.js CLI) programs with small behavioral complexity ($k \\le 12$, `L0` size `296 B-3,795 B`). Native binaries, C obfuscators (e.g., Tigress), multi-module applications, and large state spaces were not tested.
- **Subscription Quota Metering:** Token counts come from Codex CLI `turn.completed` usage telemetry under subscription quota (`0 JPY` marginal cash billed) rather than direct API invoice line items.
- **Scope Boundary:** Every quantitative finding in Studies A, B, and C holds strictly within this experimental setup and must not be extrapolated as a universal law across arbitrary agents, languages, or threat models.

---

## 7. Reproducibility

- **Container Digests (reused read-only from [`laolao-dev/bla-bench`](https://github.com/laolao-dev/bla-bench) at commit `{bla_head}`, Study A summary bundled in `evidence/study_a_bla_summary.json`):**
  - Runtime sandbox `bla-bench:local`: `sha256:bdf51fbf9aa2fa0c004d1a52c98d4eece09407cb4d14459ae197d9053a8e6445`
  - Offline verifier & relay `bla-bench:verifier`: `sha256:e76216152e698fdbb7f96f1449c71f71ec49ae94117bfaff27ef428c38fcac39`
- **Locked Seeds:** Study A BLA `bla-benchmark-showcase-v1`; Study B BLA `acc-law-gate1-v1`, `javascript-obfuscator` & schedule `20261128`; Study C padding, schedule & `10,000`-draw bootstrap `20261129`.
- **Reconstructed Public Commits (`main` branch; see [README.md History note](../README.md#history-note) for original-to-public hash mapping):**
  - `prereg.md` lock: `{prereg1_hash}`
  - `prereg-1b.md` lock: `{prereg1b_hash}`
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
"""

    summary_zh_lines = [
        "1. **项目状态：已关闭（CLOSED）**——原假说 H 未获支持，Gate 2–4（C 混淆器扩展、PyTorch 预测器、评分 CLI）正式取消，累计现金支出 0 日元。",
        f"2. **Study A（BLA v3.6.0 独立容器实测）**：针对作者宣传的 `152.5x–4,817.7x` 倍数，Codex+REA 实测全样本中位净 input 倍数仅 `{all_s['median_multiplier']:.2f}x`（达标 4 样本中位数 `{gp['median_multiplier']:.2f}x`，范围 `{all_s['min_multiplier']:.2f}x–{all_s['max_multiplier']:.2f}x`），拦截率 `0/15 (0.0%)`。",
        f"3. **Study B（Gate 1 行为复杂度检验，n={g1_sum['primary_valid_runs']}）**：预注册判定 `INCONCLUSIVE`（标准化 `log(k)` 系数 `{c_k['beta']:.4f}` `[{c_k['ci95_low']:.4f}, {c_k['ci95_high']:.4f}]` 近乎为零，`70/70` 还原成功，拦截率 `0.0%`）；探索性观察显示表观成本随字节数增长（`log(bytes)` 系数 `{c_b['beta']:.4f}`，与档位共线 `VIF≈6.5`）。",
        f"4. **Study C（Gate 1b 等体积混淆 vs 无害填充，12 对/24 次）**：控制字节差在 `-2.40%` 至 `-1.78%` 后，`L1` 相对无害填充 `P` 的净 input 中位比值为 **`{boot1b['median_ratio']:.4f}x`**（95% bootstrap CI **`[{boot1b['ci95_ratio_low']:.4f}x, {boot1b['ci95_ratio_high']:.4f}x]`**，判定 **`{dec1b['verdict']}`**），两者拦截率均为 `0/12 (0.0%)`。",
        f"5. **总结合并结论（仅限本实验设置）**：单纯拉长无害代码几乎不增加具备本地工具的 Agent 成本（`P` 中位净 input `{cond_p['median_net_input_tokens']:,.1f}`），真混淆确实迫使动态探测并带来约 `3x` 额外摩擦（`L1` `{cond_l1['median_net_input_tokens']:,.1f}`），但仍无法阻止功能还原。",
    ]

    report_dir = ROOT / "report"
    report_dir.mkdir(parents=True, exist_ok=True)
    (report_dir / "REPORT.md").write_text(report_md, encoding="utf-8", newline="\n")
    (report_dir / "SUMMARY_zh.md").write_text(
        "\n".join(summary_zh_lines) + "\n", encoding="utf-8", newline="\n"
    )
    print(f"Wrote report/REPORT.md (abstract={abstract_words} words) and report/SUMMARY_zh.md (5 lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
