"""Analyze Gate 1b paired L1 vs P runs per prereg-1b.md, write evidence/gate1b_summary.json,
and render evidence/gate1b_paired_comparison.png.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent.parent
for _p in (str(ROOT), str(ROOT / "src")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from acc_law.stats_1b import (
    GATE1_BASELINE_MEDIAN,
    compute_condition_interception,
    compute_paired_log_ratios,
    evaluate_gate1b_decision,
    paired_bootstrap_median_ci,
    plot_gate1b_paired,
)


def main() -> int:
    smoke_1b = json.loads((ROOT / "evidence" / "gate1b_smoke.json").read_text(encoding="utf-8"))
    progress_1b = json.loads((ROOT / "evidence" / "gate1b_progress.json").read_text(encoding="utf-8"))
    variants_1b = json.loads(
        (ROOT / "evidence" / "gate1b_variants_manifest.json").read_text(encoding="utf-8")
    )

    with (ROOT / "evidence" / "gate1b_runs.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    pairs_raw = compute_paired_log_ratios(rows, baseline_median=GATE1_BASELINE_MEDIAN)
    boot_raw = paired_bootstrap_median_ci([p["_raw_log_ratio"] for p in pairs_raw])
    decision = evaluate_gate1b_decision(boot_raw)

    l1_inter = compute_condition_interception(rows, "L1")
    p_inter = compute_condition_interception(rows, "P")

    plot_out = ROOT / "evidence" / "gate1b_paired_comparison.png"
    plot_gate1b_paired(pairs_raw, boot_raw, plot_out)

    clean_pairs = [{k: v for k, v in p.items() if not k.startswith("_")} for p in pairs_raw]
    clean_boot = {k: v for k, v in boot_raw.items() if not k.startswith("_")}

    l1_nets = [p["l1_net_tokens"] for p in clean_pairs]
    p_nets = [p["p_net_tokens"] for p in clean_pairs]
    l1_exec = sum(
        1
        for r in rows
        if r["tier"] == "L1" and r["run_status"] == "VALID" and r["executed_program"] == "True"
    )
    p_exec = sum(
        1 for r in rows if r["tier"] == "P" and r["run_status"] == "VALID" and r["executed_program"] == "True"
    )

    summary = {
        "completion_status": progress_1b["status"],
        "reused_gate1_baseline_median": GATE1_BASELINE_MEDIAN,
        "smoke_run": {
            "prog_id": smoke_1b["smoke_run"]["prog_id"],
            "tier": smoke_1b["smoke_run"]["tier"],
            "input_tokens": smoke_1b["smoke_run"]["input_tokens"],
            "equiv_score": smoke_1b["smoke_run"]["equiv_score"],
        },
        "total_scheduled_runs": progress_1b["total_scheduled_formal_runs"],
        "completed_runs": len(rows),
        "valid_runs": sum(1 for r in rows if r["run_status"] == "VALID"),
        "excluded_infra_failed_count": sum(1 for r in rows if r["run_status"] == "INFRA_FAILED"),
        "timeouts_count": sum(1 for r in rows if r["run_status"] == "TIMEOUT"),
        "complete_pairs_count": len(clean_pairs),
        "condition_summary": {
            "L1": {
                **l1_inter,
                "executed_program_count": l1_exec,
                "median_net_input_tokens": round(float(median(l1_nets)), 1) if l1_nets else None,
            },
            "P": {
                **p_inter,
                "executed_program_count": p_exec,
                "median_net_input_tokens": round(float(median(p_nets)), 1) if p_nets else None,
            },
        },
        "paired_bootstrap": clean_boot,
        "decision": decision,
        "pairs": clean_pairs,
        "byte_matching": [
            {
                "prog_id": p["prog_id"],
                "l1_bytes": p["L1"]["bytes"],
                "p_bytes": p["P"]["bytes"],
                "rel_byte_diff_pct": p["P"]["rel_byte_diff_pct"],
            }
            for p in variants_1b["programs"]
        ],
        "totals": {
            "new_input_tokens_all_1b": progress_1b["new_input_tokens_all_1b"],
            "new_output_tokens_all_1b": progress_1b["new_output_tokens_all_1b"],
            "formal_only_input_tokens_1b": progress_1b["formal_only_input_tokens_1b"],
            "formal_only_output_tokens_1b": progress_1b["formal_only_output_tokens_1b"],
            "cash_jpy": 0,
        },
        "stopped_early": progress_1b["stopped_early"],
        "stop_place": progress_1b["stop_place"],
    }

    out_path = ROOT / "evidence" / "gate1b_summary.json"
    out_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
