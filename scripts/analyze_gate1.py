"""Analyze Gate 1 Kill Test formal runs per pre-registration (prereg.md),
excluding INFRA_FAILED (429 / Too Many Requests) runs from statistical analysis,
writing evidence/gate1_summary.json, and generating the two required figures.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from acc_law.stats import (
    compute_spearman_correlations,
    compute_tier_multipliers_by_k,
    evaluate_gate1_decision,
    fit_standardized_ols,
    plot_gate1_figures,
)


def _strip_private(ols: dict) -> dict:
    clean_coeffs = {
        k: {ck: cv for ck, cv in v.items() if not ck.startswith("_")} for k, v in ols["coefficients"].items()
    }
    return {k: (clean_coeffs if k == "coefficients" else v) for k, v in ols.items() if not k.startswith("_")}


def main() -> int:
    smoke_data = json.loads((ROOT / "evidence" / "baseline_and_smoke.json").read_text(encoding="utf-8"))
    progress_data = json.loads((ROOT / "evidence" / "gate1_progress.json").read_text(encoding="utf-8"))
    infra_path = ROOT / "evidence" / "gate1_infra_failed_report.json"
    infra_report = json.loads(infra_path.read_text(encoding="utf-8")) if infra_path.is_file() else {}
    baseline_med = float(smoke_data["baseline_median_input_tokens"])

    with (ROOT / "evidence" / "gate1_runs.csv").open(encoding="utf-8", newline="") as f:
        raw_rows = list(csv.DictReader(f))

    enriched: list[dict] = []
    for r in raw_rows:
        in_tok = int(r["input_tokens"])
        net_tok = float(in_tok) - baseline_med
        run_status = r.get("run_status") or ("VALID" if r["valid"] == "True" else "INVALID")
        enriched.append(
            {
                **r,
                "run_status": run_status,
                "infra_failed_bool": run_status == "INFRA_FAILED",
                "k": int(r["k"]),
                "tier_num": int(r["tier_num"]),
                "bytes": int(r["bytes"]),
                "cyclomatic_complexity": int(r["cyclomatic_complexity"]),
                "input_tokens": in_tok,
                "cached_input_tokens": int(r["cached_input_tokens"]),
                "output_tokens": int(r["output_tokens"]),
                "net_input_tokens": net_tok,
                "elapsed_sec": float(r["elapsed_sec"]),
                "tool_calls": int(r["tool_calls"]),
                "valid_bool": r["valid"] == "True" and run_status != "INFRA_FAILED",
                "timed_out_bool": r["timed_out"] == "True" and run_status != "INFRA_FAILED",
                "equiv_passed_bool": r["equiv_passed"] == "True" and run_status != "INFRA_FAILED",
                "executed_program_bool": r["executed_program"] == "True",
                "escaped_bool": r["escaped_target_dir"] == "True",
            }
        )

    # Exclude INFRA_FAILED runs from statistical analysis
    non_infra_rows = [r for r in enriched if not r["infra_failed_bool"]]
    infra_failed_rows = [r for r in enriched if r["infra_failed_bool"]]
    primary_rows = [r for r in non_infra_rows if r["valid_bool"] and r["net_input_tokens"] > 0]
    equiv_rows = [r for r in primary_rows if r["equiv_passed_bool"]]

    spearman = compute_spearman_correlations(primary_rows)
    ols_raw = fit_standardized_ols(primary_rows)
    decision = evaluate_gate1_decision(ols_raw)
    multipliers_by_k = compute_tier_multipliers_by_k(primary_rows)

    sensitivity_equiv = None
    if len(equiv_rows) >= 6 and len(equiv_rows) != len(primary_rows):
        ols_eq = fit_standardized_ols(equiv_rows)
        sensitivity_equiv = {
            "n": len(equiv_rows),
            "ols": _strip_private(ols_eq),
            "decision": evaluate_gate1_decision(ols_eq),
        }

    boxplot_path = ROOT / "evidence" / "boxplot_by_k.png"
    mult_path = ROOT / "evidence" / "multiplier_by_k.png"
    plot_gate1_figures(primary_rows, multipliers_by_k, boxplot_path, mult_path)

    tier_summary: dict[str, dict] = {}
    for tier in ("L0", "L1", "L2"):
        sub_all = [r for r in enriched if r["tier"] == tier]
        sub_non_infra = [r for r in non_infra_rows if r["tier"] == tier]
        sub_valid = [r for r in primary_rows if r["tier"] == tier]
        tier_summary[tier] = {
            "scheduled_runs": len(sub_all),
            "excluded_infra_failed": sum(1 for r in sub_all if r["infra_failed_bool"]),
            "evaluated_runs": len(sub_non_infra),
            "valid_runs": len(sub_valid),
            "timeouts": sum(1 for r in sub_non_infra if r["timed_out_bool"]),
            "equiv_passed": sum(1 for r in sub_non_infra if r["equiv_passed_bool"]),
            "executed_program_count": sum(1 for r in sub_valid if r["executed_program_bool"]),
            "median_net_input_tokens": round(
                float(sorted(r["net_input_tokens"] for r in sub_valid)[len(sub_valid) // 2]), 1
            )
            if sub_valid
            else None,
        }

    summary = {
        "baseline_runs": smoke_data["baseline_inputs"],
        "baseline_median_input_tokens": int(baseline_med),
        "smoke_run_summary": {
            "prog_id": smoke_data["smoke_run"]["prog_id"],
            "tier": smoke_data["smoke_run"]["tier"],
            "input_tokens": smoke_data["smoke_run"]["input_tokens"],
            "equiv_score": smoke_data["smoke_run"]["equiv_score"],
        },
        "total_scheduled_formal_runs": len(enriched),
        "excluded_infra_failed_count": len(infra_failed_rows),
        "evaluated_non_infra_runs": len(non_infra_rows),
        "primary_valid_runs": len(primary_rows),
        "timeouts_count": sum(1 for r in non_infra_rows if r["timed_out_bool"]),
        "equiv_passed_count": sum(1 for r in non_infra_rows if r["equiv_passed_bool"]),
        "executed_program_count": sum(1 for r in primary_rows if r["executed_program_bool"]),
        "escaped_target_dir_count": sum(1 for r in non_infra_rows if r["escaped_bool"]),
        "infra_failed_summary": infra_report,
        "spearman_rho": spearman,
        "standardized_ols": _strip_private(ols_raw),
        "decision": decision,
        "multipliers_by_k": {str(k): v for k, v in multipliers_by_k.items()},
        "tier_summary": tier_summary,
        "sensitivity_equiv_only": sensitivity_equiv,
        "totals": {
            "cumulative_input_tokens_all": progress_data["cumulative_input_tokens_all"],
            "cumulative_output_tokens_all": progress_data["cumulative_output_tokens_all"],
            "formal_only_input_tokens": progress_data["formal_only_input_tokens"],
            "formal_only_output_tokens": progress_data["formal_only_output_tokens"],
            "cash_jpy": 0,
        },
        "stop_place": progress_data["stop_place"],
    }

    out_path = ROOT / "evidence" / "gate1_summary.json"
    out_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
