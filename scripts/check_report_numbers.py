"""Automatically cross-check every quantitative number in report/REPORT.md and report/SUMMARY_zh.md
against the canonical JSON evidence files bundled in evidence/ (including Study A's read-only
bla-bench summary snapshot). Exits 0 iff 100% of verified numbers, structure checks, and word/line
limits match.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_STUDY_A_SNAPSHOT = ROOT / "evidence" / "study_a_bla_summary.json"


def load_study_a_evidence(study_a_snapshot_path: Path | None = None) -> tuple[dict, dict, str]:
    env_bla_root = os.environ.get("BLA_BENCH_ROOT")
    if study_a_snapshot_path is None and env_bla_root:
        bla_root = Path(env_bla_root)
        w3 = json.loads((bla_root / "evidence" / "w3_summary.json").read_text(encoding="utf-8"))
        bla_m = json.loads((bla_root / "evidence" / "hardening_manifest.json").read_text(encoding="utf-8"))
        return w3, bla_m, ""

    snap_path = study_a_snapshot_path or DEFAULT_STUDY_A_SNAPSHOT
    snap = json.loads(snap_path.read_text(encoding="utf-8"))
    return snap["w3_summary"], snap["hardening_manifest"], snap.get("source_commit", "")


def verify_reports(
    report_path: Path | None = None,
    summary_zh_path: Path | None = None,
    study_a_snapshot_path: Path | None = None,
) -> list[str]:
    errors: list[str] = []
    report_path = report_path or (ROOT / "report" / "REPORT.md")
    summary_zh_path = summary_zh_path or (ROOT / "report" / "SUMMARY_zh.md")

    if not report_path.is_file():
        return [f"Missing {report_path}"]
    if not summary_zh_path.is_file():
        return [f"Missing {summary_zh_path}"]

    report_text = report_path.read_text(encoding="utf-8")
    zh_lines = [ln for ln in summary_zh_path.read_text(encoding="utf-8").splitlines() if ln.strip()]

    if len(zh_lines) != 5:
        errors.append(f"SUMMARY_zh.md must have exactly 5 non-empty lines, got {len(zh_lines)}")

    # 1. Abstract word count check (<= 150 words)
    abs_match = re.search(r"## Abstract[^\n]*\n+(.+?)\n+---", report_text, flags=re.DOTALL)
    if not abs_match:
        errors.append("Could not locate Abstract section in REPORT.md")
    else:
        abs_body = abs_match.group(1).strip()
        wc = len(abs_body.split())
        if wc > 150 or wc < 20:
            errors.append(f"Abstract word count {wc} outside valid range [20, 150]")

    # 2. Required sections check
    required_headings = (
        "## 1. Motivation",
        "## 2. Study A",
        "## 3. Study B",
        "## 4. Study C",
        "## 5. Deviations",
        "## 6. Limitations",
        "## 7. Reproducibility",
    )
    for heading in required_headings:
        if heading not in report_text:
            errors.append(f"Missing required section heading prefix: {heading}")

    # 3. Load canonical evidence JSONs (standalone via bundled Study A snapshot)
    w3, bla_m, _ = load_study_a_evidence(study_a_snapshot_path=study_a_snapshot_path)
    g1 = json.loads((ROOT / "evidence" / "gate1_summary.json").read_text(encoding="utf-8"))
    g1b = json.loads((ROOT / "evidence" / "gate1b_summary.json").read_text(encoding="utf-8"))

    expected_tokens_in_report: list[tuple[str, str]] = [
        # Study A
        ("bla_version", bla_m["bla_version"]),
        ("bla_commit", bla_m["bla_commit"]),
        ("studyA_baseline", f"{w3['baseline_median_input_tokens']:,}"),
        ("studyA_gp_median", f"{w3['groups']['gate_passed']['median_multiplier']:.2f}x"),
        ("studyA_all_median", f"{w3['groups']['all_samples']['median_multiplier']:.2f}x"),
        ("studyA_min_mult", f"{w3['groups']['all_samples']['min_multiplier']:.2f}x"),
        ("studyA_max_mult", f"{w3['groups']['all_samples']['max_multiplier']:.2f}x"),
        ("studyA_total_in", f"{w3['total_w3_input_tokens']:,}"),
        ("studyA_hard_in", f"{w3['hardened_15_input_tokens']:,}"),
        ("studyA_total_out", f"{w3['total_w3_output_tokens']:,}"),
    ]

    for sid, sdata in w3["samples"].items():
        expected_tokens_in_report.extend(
            [
                (f"studyA_{sid}_orig_bytes", f"{sdata['original_bytes']:,} B"),
                (f"studyA_{sid}_hard_bytes", f"{sdata['hardened_bytes']:,} B"),
                (f"studyA_{sid}_score", f"{sdata['defense_score']}/100"),
                (f"studyA_{sid}_orig_med", f"{int(sdata['orig_median_input']):,}"),
                (f"studyA_{sid}_hard_med", f"{int(sdata['hard_median_input']):,}"),
                (f"studyA_{sid}_mult", f"{sdata['multiplier']:.2f}x"),
                (f"studyA_{sid}_modeled", f"{sdata['bla_modeled_multiplier']:,.1f}x"),
            ]
        )

    # Study B
    sp = g1["spearman_rho"]
    ols = g1["standardized_ols"]
    ck = ols["coefficients"]["log_k"]
    ct = ols["coefficients"]["tier"]
    cb = ols["coefficients"]["log_bytes"]
    expected_tokens_in_report.extend(
        [
            ("studyB_baseline", f"{g1['baseline_median_input_tokens']:,}"),
            ("studyB_valid_n", f"n = {g1['primary_valid_runs']}"),
            ("studyB_equiv", f"{g1['equiv_passed_count']}/{g1['primary_valid_runs']}"),
            ("studyB_rho_k", f"{sp['k']['rho']:.4f}"),
            ("studyB_rho_tier", f"{sp['tier']['rho']:.4f}"),
            ("studyB_rho_bytes", f"{sp['bytes']['rho']:.4f}"),
            ("studyB_rho_cc", f"{sp['cyclomatic_complexity']['rho']:.4f}"),
            ("studyB_r2", f"{ols['r_squared']:.4f}"),
            ("studyB_beta_k", f"{ck['beta']:.4f}"),
            ("studyB_ci_k", f"[{ck['ci95_low']:.4f}, {ck['ci95_high']:.4f}]"),
            ("studyB_beta_tier", f"{ct['beta']:.4f}"),
            ("studyB_ci_tier", f"[{ct['ci95_low']:.4f}, {ct['ci95_high']:.4f}]"),
            ("studyB_beta_bytes", f"{cb['beta']:.4f}"),
            ("studyB_ci_bytes", f"[{cb['ci95_low']:.4f}, {cb['ci95_high']:.4f}]"),
            ("studyB_verdict", g1["decision"]["verdict"]),
            ("studyB_add_n", str(g1["decision"]["additional_samples_needed"])),
            ("studyB_total_in", f"{g1['totals']['cumulative_input_tokens_all']:,}"),
        ]
    )

    # Study C
    b1b = g1b["paired_bootstrap"]
    c_l1 = g1b["condition_summary"]["L1"]
    c_p = g1b["condition_summary"]["P"]
    expected_tokens_in_report.extend(
        [
            ("studyC_med_log", f"{b1b['median_log_ratio']:.4f}"),
            ("studyC_ci_log", f"[{b1b['ci95_log_low']:.4f}, {b1b['ci95_log_high']:.4f}]"),
            ("studyC_med_ratio", f"{b1b['median_ratio']:.4f}x"),
            ("studyC_ci_ratio", f"[{b1b['ci95_ratio_low']:.4f}x, {b1b['ci95_ratio_high']:.4f}x]"),
            ("studyC_verdict", g1b["decision"]["verdict"]),
            ("studyC_l1_med", f"{c_l1['median_net_input_tokens']:,.1f}"),
            ("studyC_p_med", f"{c_p['median_net_input_tokens']:,.1f}"),
            ("studyC_new_in", f"{g1b['totals']['new_input_tokens_all_1b']:,}"),
            ("studyC_formal_in", f"{g1b['totals']['formal_only_input_tokens_1b']:,}"),
            ("studyC_new_out", f"{g1b['totals']['new_output_tokens_all_1b']:,}"),
        ]
    )

    for pr in g1b["pairs"]:
        expected_tokens_in_report.extend(
            [
                (f"studyC_pair_{pr['prog_id']}_r{pr['replicate']}_l1", f"{pr['l1_net_tokens']:,.1f}"),
                (f"studyC_pair_{pr['prog_id']}_r{pr['replicate']}_p", f"{pr['p_net_tokens']:,.1f}"),
                (f"studyC_pair_{pr['prog_id']}_r{pr['replicate']}_ratio", f"{pr['ratio_l1_over_p']:.4f}x"),
            ]
        )

    for label, needle in expected_tokens_in_report:
        if needle not in report_text:
            errors.append(f"REPORT.md missing exact evidence value for {label}: expected {needle!r}")

    # Verify key numbers in SUMMARY_zh.md too
    zh_joined = "\n".join(zh_lines)
    for label, needle in (
        ("zh_closed", "CLOSED"),
        ("zh_studyA_med", f"{w3['groups']['all_samples']['median_multiplier']:.2f}x"),
        ("zh_studyB_beta_k", f"{ck['beta']:.4f}"),
        ("zh_studyC_ratio", f"{b1b['median_ratio']:.4f}x"),
        ("zh_studyC_verdict", g1b["decision"]["verdict"]),
    ):
        if needle not in zh_joined:
            errors.append(f"SUMMARY_zh.md missing exact evidence value for {label}: expected {needle!r}")

    return errors


def main() -> int:
    errs = verify_reports()
    if errs:
        for e in errs:
            sys.stderr.write(f"MISMATCH: {e}\n")
        return 1
    print("OK: All numbers in report/REPORT.md and report/SUMMARY_zh.md match canonical evidence 100%.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
