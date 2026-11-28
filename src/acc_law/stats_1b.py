"""Pre-registered Gate 1b statistical analysis: paired log-ratio median, 10,000-resample paired
bootstrap 95% CI, equivalence/extra/less decision rule, interception rates, and paired comparison plot.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from pathlib import Path
from statistics import median

import numpy as np

GATE1_BASELINE_MEDIAN = 11_090
BOOTSTRAP_SAMPLES = 10_000
BOOTSTRAP_SEED = 20261129
EQUIV_LOW_RATIO = 0.8
EQUIV_HIGH_RATIO = 1.25
LOG_EQUIV_LOW = math.log(EQUIV_LOW_RATIO)
LOG_EQUIV_HIGH = math.log(EQUIV_HIGH_RATIO)


def compute_paired_log_ratios(
    rows: Sequence[dict],
    baseline_median: float = GATE1_BASELINE_MEDIAN,
) -> list[dict]:
    """Pair valid L1 and P runs by (prog_id, replicate) and compute log(net_L1 / net_P)."""
    by_cell: dict[tuple[str, int, str], dict] = {}
    for r in rows:
        if r.get("run_status") == "INFRA_FAILED":
            continue
        is_valid = r.get("valid") is True or r.get("valid") == "True"
        if not is_valid:
            continue
        net_tok = float(r["input_tokens"]) - float(baseline_median)
        if net_tok <= 0:
            continue
        prog_id = str(r["prog_id"])
        rep = int(r["replicate"])
        cond = str(r["tier"])
        by_cell[(prog_id, rep, cond)] = {**r, "net_input_tokens": net_tok}

    prog_reps = sorted({(pid, rep) for (pid, rep, _c) in by_cell})
    pairs: list[dict] = []
    for pid, rep in prog_reps:
        l1_row = by_cell.get((pid, rep, "L1"))
        p_row = by_cell.get((pid, rep, "P"))
        if l1_row is None or p_row is None:
            continue
        net_l1 = float(l1_row["net_input_tokens"])
        net_p = float(p_row["net_input_tokens"])
        ratio = net_l1 / net_p
        log_ratio = math.log(ratio)
        pairs.append(
            {
                "prog_id": pid,
                "family": str(l1_row["family"]),
                "k": int(l1_row["k"]),
                "replicate": rep,
                "l1_input_tokens": int(l1_row["input_tokens"]),
                "p_input_tokens": int(p_row["input_tokens"]),
                "l1_net_tokens": round(net_l1, 1),
                "p_net_tokens": round(net_p, 1),
                "ratio_l1_over_p": round(ratio, 4),
                "log_ratio": round(log_ratio, 6),
                "_raw_log_ratio": log_ratio,
            }
        )
    return pairs


def paired_bootstrap_median_ci(
    log_ratios: Sequence[float],
    n_boot: int = BOOTSTRAP_SAMPLES,
    seed: int = BOOTSTRAP_SEED,
) -> dict[str, float]:
    """Compute sample median and 95% percentile paired bootstrap CI over paired log-ratios."""
    arr = np.asarray(log_ratios, dtype=float)
    m = len(arr)
    if m < 2:
        raise ValueError(f"Need at least 2 complete pairs for paired bootstrap, got {m}")

    obs_med_log = float(np.median(arr))
    rng = np.random.default_rng(seed)
    indices = rng.integers(0, m, size=(n_boot, m))
    boot_samples = arr[indices]
    boot_medians = np.median(boot_samples, axis=1)
    ci_low_log, ci_high_log = (float(x) for x in np.quantile(boot_medians, [0.025, 0.975]))

    return {
        "n_pairs": m,
        "bootstrap_samples": n_boot,
        "seed": seed,
        "median_log_ratio": round(obs_med_log, 4),
        "ci95_log_low": round(ci_low_log, 4),
        "ci95_log_high": round(ci_high_log, 4),
        "median_ratio": round(math.exp(obs_med_log), 4),
        "ci95_ratio_low": round(math.exp(ci_low_log), 4),
        "ci95_ratio_high": round(math.exp(ci_high_log), 4),
        "_raw_ci_log_low": ci_low_log,
        "_raw_ci_log_high": ci_high_log,
        "_raw_med_log": obs_med_log,
    }


def evaluate_gate1b_decision(boot_result: dict[str, float]) -> dict:
    """Apply pre-registered Gate 1b Item 5 decision rule against [log(0.8), log(1.25)]:
    - EQUIVALENT: CI completely inside [log(0.8), log(1.25)]
    - EXTRA: CI lower bound > log(1.25)
    - LESS: CI upper bound < log(0.8)
    - INCONCLUSIVE: otherwise
    """
    low = float(boot_result["_raw_ci_log_low"])
    high = float(boot_result["_raw_ci_log_high"])
    med = float(boot_result["_raw_med_log"])
    r_med = math.exp(med)
    r_low = math.exp(low)
    r_high = math.exp(high)

    if low >= LOG_EQUIV_LOW and high <= LOG_EQUIV_HIGH:
        verdict = "EQUIVALENT"
        reason = (
            f"95% bootstrap CI [{low:.4f}, {high:.4f}] (ratio [{r_low:.2f}x, {r_high:.2f}x], "
            f"median {r_med:.2f}x) lies completely within [ln(0.8), ln(1.25)] = [{LOG_EQUIV_LOW:.4f}, {LOG_EQUIV_HIGH:.4f}]"
        )
    elif low > LOG_EQUIV_HIGH:
        verdict = "EXTRA"
        reason = (
            f"95% bootstrap CI lower bound {low:.4f} (ratio {r_low:.2f}x, median {r_med:.2f}x) "
            f"> ln(1.25) = {LOG_EQUIV_HIGH:.4f} (1.25x)"
        )
    elif high < LOG_EQUIV_LOW:
        verdict = "LESS"
        reason = (
            f"95% bootstrap CI upper bound {high:.4f} (ratio {r_high:.2f}x, median {r_med:.2f}x) "
            f"< ln(0.8) = {LOG_EQUIV_LOW:.4f} (0.80x)"
        )
    else:
        verdict = "INCONCLUSIVE"
        reason = (
            f"95% bootstrap CI [{low:.4f}, {high:.4f}] (ratio [{r_low:.2f}x, {r_high:.2f}x], "
            f"median {r_med:.2f}x) straddles equivalence bounds [0.80x, 1.25x]"
        )

    return {
        "verdict": verdict,
        "reason": reason,
        "bounds_log": [round(LOG_EQUIV_LOW, 4), round(LOG_EQUIV_HIGH, 4)],
        "bounds_ratio": [EQUIV_LOW_RATIO, EQUIV_HIGH_RATIO],
    }


def compute_condition_interception(rows: Sequence[dict], condition: str) -> dict:
    sub = [r for r in rows if str(r.get("tier")) == condition and r.get("run_status") != "INFRA_FAILED"]
    total = len(sub)
    passed = sum(1 for r in sub if r.get("equiv_passed") is True or r.get("equiv_passed") == "True")
    intercepted = total - passed
    return {
        "condition": condition,
        "evaluated_runs": total,
        "equiv_passed": passed,
        "intercepted": intercepted,
        "success_rate": round(passed / total, 4) if total else None,
        "interception_rate": round(intercepted / total, 4) if total else None,
    }


def plot_gate1b_paired(
    pairs: Sequence[dict],
    boot_result: dict[str, float],
    out_png: Path,
) -> None:
    """Plot paired L1 vs P net input tokens and L1/P ratios across the 6 Gate 1b programs."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Microsoft YaHei", "Arial"]
    plt.rcParams["axes.unicode_minus"] = False

    prog_order = ["a_k3", "a_k12", "b_k3", "b_k12", "c_k3", "c_k12"]
    present_progs = [p for p in prog_order if any(pr["prog_id"] == p for pr in pairs)]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.6), gridspec_kw={"width_ratios": [1.3, 1.0]})

    x = np.arange(len(present_progs), dtype=float)
    width = 0.34

    p_means = []
    l1_means = []
    for idx, pid in enumerate(present_progs):
        sub = [pr for pr in pairs if pr["prog_id"] == pid]
        p_vals = [pr["p_net_tokens"] / 1000.0 for pr in sub]
        l1_vals = [pr["l1_net_tokens"] / 1000.0 for pr in sub]
        p_means.append(float(median(p_vals)))
        l1_means.append(float(median(l1_vals)))

        # Draw paired replicate lines
        for pr in sub:
            yp = pr["p_net_tokens"] / 1000.0
            yl = pr["l1_net_tokens"] / 1000.0
            ax1.plot(
                [idx - width / 2, idx + width / 2],
                [yp, yl],
                color="#475569",
                alpha=0.55,
                linewidth=1.1,
                zorder=3,
            )
            ax1.scatter([idx - width / 2], [yp], color="#0d9488", edgecolors="#0f172a", s=34, zorder=4)
            ax1.scatter([idx + width / 2], [yl], color="#f59e0b", edgecolors="#0f172a", s=34, zorder=4)

    ax1.bar(
        x - width / 2, p_means, width=width, color="#0d9488", alpha=0.65, label="P (Matched Benign Padding)"
    )
    ax1.bar(
        x + width / 2, l1_means, width=width, color="#f59e0b", alpha=0.65, label="L1 (js-obfuscator high)"
    )
    ax1.set_xticks(x)
    ax1.set_xticklabels(present_progs, fontsize=10)
    ax1.set_ylabel("Net Input Tokens (thousands, baseline 11,090 deducted)", fontsize=10)
    ax1.set_title(
        "Paired Net Input Cost per Program (P vs. L1 at Matched Bytes)", fontsize=10.8, fontweight="bold"
    )
    ax1.grid(axis="y", linestyle=":", alpha=0.55)
    ax1.legend(loc="upper left", fontsize=9.2)

    # Right panel: Paired ratio L1 / P per program + overall median & 95% CI
    ax2.axhspan(
        EQUIV_LOW_RATIO,
        EQUIV_HIGH_RATIO,
        color="#bbf7d0",
        alpha=0.45,
        label="Equivalence Band [0.80x, 1.25x]",
    )
    ax2.axhline(1.0, color="#334155", linestyle="--", linewidth=1.0)
    ax2.axhline(EQUIV_HIGH_RATIO, color="#16a34a", linestyle=":", linewidth=1.0)
    ax2.axhline(EQUIV_LOW_RATIO, color="#16a34a", linestyle=":", linewidth=1.0)

    for idx, pid in enumerate(present_progs):
        sub = [pr for pr in pairs if pr["prog_id"] == pid]
        ratios = [pr["ratio_l1_over_p"] for pr in sub]
        med_r = float(median(ratios))
        ax2.bar([idx], [med_r], width=0.46, color="#6366f1", alpha=0.72)
        for rv in ratios:
            ax2.scatter([idx], [rv], color="#312e81", s=32, zorder=4)
        ax2.text(
            idx,
            max(ratios) + 0.06,
            f"{med_r:.2f}x",
            ha="center",
            va="bottom",
            fontsize=8.8,
            fontweight="bold",
        )

    ax2.set_xticks(x)
    ax2.set_xticklabels(present_progs, fontsize=10)
    ax2.set_ylabel("Paired Net Input Ratio (L1 / P)", fontsize=10)
    ax2.set_title(
        f"Overall Median L1/P = {boot_result['median_ratio']:.2f}x "
        f"(95% CI [{boot_result['ci95_ratio_low']:.2f}x, {boot_result['ci95_ratio_high']:.2f}x])",
        fontsize=10.5,
        fontweight="bold",
    )
    all_r = [pr["ratio_l1_over_p"] for pr in pairs] + [EQUIV_HIGH_RATIO, boot_result["ci95_ratio_high"]]
    ax2.set_ylim(0, max(all_r) * 1.22)
    ax2.grid(axis="y", linestyle=":", alpha=0.55)
    ax2.legend(loc="upper left", fontsize=9.0)

    fig.suptitle(
        "Gate 1b: Matched-Volume Obfuscation (L1) vs. Benign Utility Padding (P)",
        fontsize=12.0,
        fontweight="bold",
    )
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=180)
    plt.close(fig)
