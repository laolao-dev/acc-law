"""Pre-registered statistical analysis, Gate 1 decision rule, sample-size calculator, and plots."""

from __future__ import annotations

import math
from collections.abc import Sequence
from pathlib import Path
from statistics import median

import numpy as np
from scipy import stats as sp_stats


def compute_net_tokens(input_tokens: Sequence[int | float], baseline_median: float) -> list[float]:
    return [float(t) - float(baseline_median) for t in input_tokens]


def compute_spearman_correlations(rows: Sequence[dict]) -> dict[str, dict[str, float]]:
    """Compute Spearman rho (with midrank ties and two-sided p-value) for net_input_tokens vs
    k, tier, bytes, and cyclomatic_complexity.
    """
    if len(rows) < 3:
        raise ValueError(f"Need at least 3 rows for Spearman correlation, got {len(rows)}")
    net = np.asarray([float(r["net_input_tokens"]) for r in rows], dtype=float)
    targets = {
        "k": np.asarray([float(r["k"]) for r in rows], dtype=float),
        "tier": np.asarray([float(r["tier_num"]) for r in rows], dtype=float),
        "bytes": np.asarray([float(r["bytes"]) for r in rows], dtype=float),
        "cyclomatic_complexity": np.asarray([float(r["cyclomatic_complexity"]) for r in rows], dtype=float),
    }
    out: dict[str, dict[str, float]] = {}
    for name, vec in targets.items():
        if np.all(vec == vec[0]) or np.all(net == net[0]):
            out[name] = {"rho": 0.0, "p_value": 1.0}
            continue
        res = sp_stats.spearmanr(net, vec)
        out[name] = {
            "rho": round(float(res.statistic), 4),
            "p_value": float(res.pvalue),
        }
    return out


def fit_standardized_ols(rows: Sequence[dict]) -> dict:
    """Fit pre-registered standardized OLS regression:
      log(net_input_tokens) ~ log(k) + tier + log(bytes)
    with sample z-scoring (ddof=1), intercept, exact t_{0.975, n-4} 95% confidence intervals, and VIFs.
    """
    n = len(rows)
    if n < 6:
        raise ValueError(f"Need at least 6 valid runs to fit 3-predictor OLS with CIs, got {n}")

    y_raw = np.log(np.asarray([float(r["net_input_tokens"]) for r in rows], dtype=float))
    x_log_k = np.log(np.asarray([float(r["k"]) for r in rows], dtype=float))
    x_tier = np.asarray([float(r["tier_num"]) for r in rows], dtype=float)
    x_log_bytes = np.log(np.asarray([float(r["bytes"]) for r in rows], dtype=float))

    if np.any(~np.isfinite(y_raw)):
        raise ValueError("Non-finite log(net_input_tokens) encountered; ensure net_input_tokens > 0")

    def zscore(v: np.ndarray, label: str) -> np.ndarray:
        sd = float(np.std(v, ddof=1))
        if sd <= 0.0:
            raise ValueError(f"Predictor/outcome {label} has zero sample variance")
        return (v - float(np.mean(v))) / sd

    y_z = zscore(y_raw, "log_net_tokens")
    x1_z = zscore(x_log_k, "log_k")
    x2_z = zscore(x_tier, "tier")
    x3_z = zscore(x_log_bytes, "log_bytes")

    design = np.column_stack([np.ones(n, dtype=float), x1_z, x2_z, x3_z])
    df_resid = n - 4
    beta, _, _, _ = np.linalg.lstsq(design, y_z, rcond=None)
    y_hat = design @ beta
    resid = y_z - y_hat
    rss = float(resid @ resid)
    tss = float(np.sum((y_z - float(np.mean(y_z))) ** 2))
    r_squared = 1.0 - rss / tss if tss > 0 else 0.0
    adj_r_squared = 1.0 - (1.0 - r_squared) * (n - 1) / df_resid

    sigma2 = rss / df_resid
    xtx_inv = np.linalg.inv(design.T @ design)
    cov_beta = sigma2 * xtx_inv
    se = np.sqrt(np.diag(cov_beta))
    t_crit = float(sp_stats.t.ppf(0.975, df=df_resid))

    # Compute VIFs on the 3 standardized predictors
    pred_mat = np.column_stack([x1_z, x2_z, x3_z])
    vifs: dict[str, float] = {}
    pred_names = ("log_k", "tier", "log_bytes")
    for idx, pname in enumerate(pred_names):
        others = np.delete(pred_mat, idx, axis=1)
        others_design = np.column_stack([np.ones(n, dtype=float), others])
        b_aux, *_ = np.linalg.lstsq(others_design, pred_mat[:, idx], rcond=None)
        r2_aux = 1.0 - float(np.sum((pred_mat[:, idx] - others_design @ b_aux) ** 2)) / float(
            np.sum(pred_mat[:, idx] ** 2)
        )
        vifs[pname] = round(1.0 / max(1e-12, 1.0 - r2_aux), 3)

    coeffs: dict[str, dict[str, float]] = {}
    for j, name in enumerate(("intercept", "log_k", "tier", "log_bytes")):
        est = float(beta[j])
        err = float(se[j])
        t_stat = est / err if err > 0 else 0.0
        p_val = float(2.0 * sp_stats.t.sf(abs(t_stat), df=df_resid)) if err > 0 else 1.0
        coeffs[name] = {
            "beta": round(est, 4),
            "se": round(err, 4),
            "ci95_low": round(est - t_crit * err, 4),
            "ci95_high": round(est + t_crit * err, 4),
            "t_stat": round(t_stat, 4),
            "p_value": p_val,
            "_raw_beta": est,
            "_raw_se": err,
        }

    # Covariance between beta_log_k (col 1) and beta_tier (col 2) for contrast diagnostics
    diff_var = float(cov_beta[1, 1] + cov_beta[2, 2] - 2.0 * cov_beta[1, 2])
    diff_se = math.sqrt(max(0.0, diff_var))

    return {
        "n": n,
        "df_resid": df_resid,
        "r_squared": round(r_squared, 4),
        "adj_r_squared": round(adj_r_squared, 4),
        "t_crit_95": round(t_crit, 4),
        "vifs": vifs,
        "coefficients": coeffs,
        "diff_log_k_minus_tier_se": round(diff_se, 4),
        "_raw_diff_se": diff_se,
    }


def evaluate_gate1_decision(ols_result: dict) -> dict:
    """Apply pre-registered Item 7 decision rule:
    - PASS: beta_log_k > beta_tier AND CI95(beta_log_k).low > CI95(beta_tier).high
    - KILL: beta_tier >= beta_log_k
    - INCONCLUSIVE: beta_log_k > beta_tier with overlapping 95% CIs; compute additional samples needed.
    """
    n = int(ols_result["n"])
    c_k = ols_result["coefficients"]["log_k"]
    c_t = ols_result["coefficients"]["tier"]

    b_k = float(c_k["_raw_beta"])
    b_t = float(c_t["_raw_beta"])
    se_k = float(c_k["_raw_se"])
    se_t = float(c_t["_raw_se"])
    t_crit = float(sp_stats.t.ppf(0.975, df=int(ols_result["df_resid"])))

    ci_k_low = b_k - t_crit * se_k
    ci_k_high = b_k + t_crit * se_k
    ci_t_low = b_t - t_crit * se_t
    ci_t_high = b_t + t_crit * se_t

    if b_t >= b_k:
        return {
            "verdict": "KILL",
            "reason": f"beta_tier ({b_t:.4f}) >= beta_log_k ({b_k:.4f})",
            "ci_overlap": not (ci_k_low > ci_t_high or ci_t_low > ci_k_high),
            "additional_samples_needed": 0,
            "total_samples_needed": n,
        }

    if ci_k_low > ci_t_high:
        return {
            "verdict": "PASS",
            "reason": (
                f"beta_log_k ({b_k:.4f}) > beta_tier ({b_t:.4f}) and 95% CIs do not overlap "
                f"([{ci_k_low:.4f}, {ci_k_high:.4f}] vs [{ci_t_low:.4f}, {ci_t_high:.4f}])"
            ),
            "ci_overlap": False,
            "additional_samples_needed": 0,
            "total_samples_needed": n,
        }

    # INCONCLUSIVE: b_k > b_t, but ci_k_low <= ci_t_high.
    delta = b_k - b_t
    scaled_se_sum = math.sqrt(n) * (se_k + se_t)
    # Start from normal approximation and increment until exact t_{0.975, m-4} satisfies non-overlap.
    approx_n = max(n + 1, math.ceil((1.959964 * scaled_se_sum / delta) ** 2))
    req_n = approx_n
    for cand_n in range(max(n + 1, approx_n - 5), approx_n + 100_000):
        t_m = float(sp_stats.t.ppf(0.975, df=cand_n - 4))
        if t_m * (scaled_se_sum / math.sqrt(cand_n)) < delta:
            req_n = cand_n
            break

    return {
        "verdict": "INCONCLUSIVE",
        "reason": (
            f"beta_log_k ({b_k:.4f}) > beta_tier ({b_t:.4f}), but 95% CIs overlap "
            f"([{ci_k_low:.4f}, {ci_k_high:.4f}] vs [{ci_t_low:.4f}, {ci_t_high:.4f}]); "
            f"need {req_n - n} additional runs (total n={req_n}) for non-overlapping 95% CIs at current effect size"
        ),
        "ci_overlap": True,
        "additional_samples_needed": req_n - n,
        "total_samples_needed": req_n,
    }


def compute_tier_multipliers_by_k(rows: Sequence[dict]) -> dict[int, dict[str, float | None]]:
    """For each fixed k in {1, 3, 6, 12}, compute median net_input_tokens per tier and multiplier vs L0."""
    result: dict[int, dict[str, float | None]] = {}
    for k in (1, 3, 6, 12):
        tier_vals: dict[str, list[float]] = {"L0": [], "L1": [], "L2": []}
        for r in rows:
            if int(r["k"]) == k and r["tier"] in tier_vals:
                tier_vals[r["tier"]].append(float(r["net_input_tokens"]))
        med_l0 = float(median(tier_vals["L0"])) if tier_vals["L0"] else None
        med_l1 = float(median(tier_vals["L1"])) if tier_vals["L1"] else None
        med_l2 = float(median(tier_vals["L2"])) if tier_vals["L2"] else None
        result[k] = {
            "L0_median_net": round(med_l0, 1) if med_l0 is not None else None,
            "L1_median_net": round(med_l1, 1) if med_l1 is not None else None,
            "L2_median_net": round(med_l2, 1) if med_l2 is not None else None,
            "L0_multiplier": 1.0 if med_l0 and med_l0 > 0 else None,
            "L1_multiplier": round(med_l1 / med_l0, 2)
            if (med_l0 and med_l0 > 0 and med_l1 is not None)
            else None,
            "L2_multiplier": round(med_l2 / med_l0, 2)
            if (med_l0 and med_l0 > 0 and med_l2 is not None)
            else None,
        }
    return result


def plot_gate1_figures(
    rows: Sequence[dict],
    multipliers_by_k: dict[int, dict[str, float | None]],
    boxplot_out: Path,
    multiplier_out: Path,
) -> None:
    """Generate the two pre-registered plots:
    1. Boxplot of net_input_tokens grouped by k, colored by obfuscation tier (L0/L1/L2).
    2. Tier multipliers at each fixed k relative to L0 median net_input_tokens.
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Microsoft YaHei", "Arial"]
    plt.rcParams["axes.unicode_minus"] = False

    ks = [1, 3, 6, 12]
    tiers = [
        ("L0", "#2563eb", "L0 (Unobfuscated)"),
        ("L1", "#f59e0b", "L1 (js-obfuscator high)"),
        ("L2", "#dc2626", "L2 (BLA bankrupt)"),
    ]

    # --- Plot 1: Grouped Boxplot by k ---
    fig1, ax1 = plt.subplots(figsize=(10.2, 5.8))
    group_centers = np.arange(len(ks), dtype=float)
    offsets = [-0.25, 0.0, 0.25]
    rng = np.random.default_rng(20261128)

    for (tier_key, color, _), offset in zip(tiers, offsets, strict=True):
        data_for_tier = []
        positions = []
        for idx, k in enumerate(ks):
            vals = [
                float(r["net_input_tokens"]) / 1000.0
                for r in rows
                if int(r["k"]) == k and r["tier"] == tier_key
            ]
            if vals:
                data_for_tier.append(vals)
                positions.append(group_centers[idx] + offset)
        if data_for_tier:
            bp = ax1.boxplot(
                data_for_tier,
                positions=positions,
                widths=0.20,
                patch_artist=True,
                showfliers=False,
                medianprops={"color": "#0f172a", "linewidth": 1.6},
            )
            for patch in bp["boxes"]:
                patch.set_facecolor(color)
                patch.set_alpha(0.62)
                patch.set_edgecolor(color)
            for pos, vals in zip(positions, data_for_tier, strict=True):
                jitter = rng.uniform(-0.05, 0.05, size=len(vals))
                ax1.scatter(
                    np.full(len(vals), pos) + jitter,
                    vals,
                    color=color,
                    edgecolors="#0f172a",
                    linewidth=0.4,
                    s=26,
                    zorder=3,
                )

    ax1.set_xticks(group_centers)
    ax1.set_xticklabels([f"k = {k}" for k in ks], fontsize=10.5)
    ax1.set_ylabel("Net Input Tokens (thousands, baseline deducted)", fontsize=10.5)
    ax1.set_xlabel("Behavioral Complexity Parameter k", fontsize=10.5)
    ax1.set_title(
        "Gate 1 Kill Test: Net Input Tokens by Behavioral Complexity k and Obfuscation Tier",
        fontsize=11.5,
        fontweight="bold",
    )
    ax1.grid(axis="y", linestyle=":", alpha=0.55)
    ax1.legend(
        handles=[Patch(facecolor=c, edgecolor=c, alpha=0.7, label=lbl) for _, c, lbl in tiers],
        loc="upper left",
        fontsize=9.5,
    )
    fig1.tight_layout()
    boxplot_out.parent.mkdir(parents=True, exist_ok=True)
    fig1.savefig(boxplot_out, dpi=180)
    plt.close(fig1)

    # --- Plot 2: Tier Multipliers at Fixed k ---
    fig2, ax2 = plt.subplots(figsize=(9.6, 5.5))
    x = np.arange(len(ks), dtype=float)
    width = 0.25
    for (tier_key, color, lbl), offset in zip(tiers, offsets, strict=True):
        mults = []
        valid_x = []
        for idx, k in enumerate(ks):
            m = multipliers_by_k.get(k, {}).get(f"{tier_key}_multiplier")
            if m is not None:
                mults.append(float(m))
                valid_x.append(x[idx] + offset)
        if mults:
            bars = ax2.bar(valid_x, mults, width=width, color=color, alpha=0.85, label=lbl)
            for bar, val in zip(bars, mults, strict=True):
                ax2.text(
                    bar.get_x() + bar.get_width() / 2.0,
                    bar.get_height() + 0.04,
                    f"{val:.2f}x",
                    ha="center",
                    va="bottom",
                    fontsize=8.6,
                    fontweight="bold",
                )

    ax2.axhline(1.0, color="#334155", linestyle="--", linewidth=1.0)
    ax2.set_xticks(x)
    ax2.set_xticklabels([f"k = {k}" for k in ks], fontsize=10.5)
    ax2.set_ylabel("Median Net Input Token Multiplier (vs. L0 at same k)", fontsize=10.5)
    ax2.set_xlabel("Behavioral Complexity Parameter k", fontsize=10.5)
    ax2.set_title(
        "Gate 1 Kill Test: Obfuscation Multipliers at Fixed Behavioral Complexity k",
        fontsize=11.5,
        fontweight="bold",
    )
    ax2.grid(axis="y", linestyle=":", alpha=0.55)
    ymax = max(
        [
            float(multipliers_by_k[k][key])
            for k in ks
            for key in ("L0_multiplier", "L1_multiplier", "L2_multiplier")
            if multipliers_by_k.get(k, {}).get(key) is not None
        ]
        or [2.0]
    )
    ax2.set_ylim(0, ymax * 1.22)
    ax2.legend(loc="upper left", fontsize=9.5)
    fig2.tight_layout()
    multiplier_out.parent.mkdir(parents=True, exist_ok=True)
    fig2.savefig(multiplier_out, dpi=180)
    plt.close(fig2)
