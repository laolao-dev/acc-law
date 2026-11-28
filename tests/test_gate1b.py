from __future__ import annotations

import math
import subprocess
import tempfile
from pathlib import Path

from acc_law.padding_1b import GATE1B_PROGRAMS, generate_padded_program_js
from acc_law.programs_spec import check_js_variant_equivalence, get_program_spec
from acc_law.stats_1b import (
    compute_condition_interception,
    compute_paired_log_ratios,
    evaluate_gate1b_decision,
    paired_bootstrap_median_ci,
)
from scripts.run_gate1b import build_alternating_1b_schedule

ROOT = Path(__file__).resolve().parent.parent


def test_padding_matches_bytes_within_5pct_and_preserves_220_equivalence() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp)
        for pid in ("a_k3", "b_k12", "c_k3"):
            spec = get_program_spec(pid)
            l0_path = ROOT / "programs" / f"{pid}.js"
            l0_src = l0_path.read_text(encoding="utf-8")
            target_b = 70_000
            padded_src = generate_padded_program_js(l0_src, target_b, pid)
            assert padded_src.startswith(l0_src)
            p_bytes = len(padded_src.encode("utf-8"))
            assert abs(p_bytes - target_b) / target_b <= 0.05

            p_path = tdir / f"{pid}_padded.js"
            p_path.write_text(padded_src, encoding="utf-8")
            ok, matched, total, msg = check_js_variant_equivalence(l0_path, p_path, spec, cli_spot_checks=4)
            assert ok and matched == total >= 200, msg


def test_alternating_schedule_strictly_alternates_l1_and_p() -> None:
    fake_manifest = {
        "programs": [
            {
                "prog_id": pid,
                "family": pid[0].upper(),
                "k": int(pid.split("k")[1]),
                "L1": {
                    "path": f"variants/L1/{pid}.js",
                    "sha256": "a" * 64,
                    "bytes": 70000,
                    "cyclomatic_complexity": 90,
                },
                "P": {
                    "path": f"variants/P/{pid}.js",
                    "sha256": "b" * 64,
                    "bytes": 70100,
                    "cyclomatic_complexity": 95,
                },
            }
            for pid in GATE1B_PROGRAMS
        ]
    }
    sched = build_alternating_1b_schedule(fake_manifest, seed=20261129)
    assert len(sched) == 24
    tiers = [u["tier"] for u in sched]
    assert tiers == ["L1", "P"] * 12


def test_gate1b_paired_bootstrap_decisions_all_four_outcomes() -> None:
    # 1) EQUIVALENT: ratios tightly clustered around 1.02x inside [0.80, 1.25]
    eq_rows = []
    for idx, pid in enumerate(GATE1B_PROGRAMS):
        for rep in (1, 2):
            p_in = 200_000 + idx * 5_000 + rep * 1_000
            l1_in = int(11_090 + (p_in - 11_090) * (1.01 + 0.01 * (idx % 3)))
            eq_rows.append(
                {
                    "prog_id": pid,
                    "family": "A",
                    "k": 3,
                    "replicate": rep,
                    "tier": "P",
                    "input_tokens": p_in,
                    "valid": True,
                    "run_status": "VALID",
                    "equiv_passed": True,
                }
            )
            eq_rows.append(
                {
                    "prog_id": pid,
                    "family": "A",
                    "k": 3,
                    "replicate": rep,
                    "tier": "L1",
                    "input_tokens": l1_in,
                    "valid": True,
                    "run_status": "VALID",
                    "equiv_passed": True,
                }
            )
    pairs_eq = compute_paired_log_ratios(eq_rows)
    assert len(pairs_eq) == 12
    boot_eq = paired_bootstrap_median_ci([p["_raw_log_ratio"] for p in pairs_eq])
    assert evaluate_gate1b_decision(boot_eq)["verdict"] == "EQUIVALENT"
    assert compute_condition_interception(eq_rows, "L1")["interception_rate"] == 0.0
    assert compute_condition_interception(eq_rows, "P")["interception_rate"] == 0.0

    # 2) EXTRA: ratios all ~2.2x (> 1.25x)
    boot_extra = paired_bootstrap_median_ci([math.log(2.1 + 0.05 * (i % 4)) for i in range(12)])
    assert evaluate_gate1b_decision(boot_extra)["verdict"] == "EXTRA"

    # 3) LESS: ratios all ~0.55x (< 0.80x)
    boot_less = paired_bootstrap_median_ci([math.log(0.52 + 0.03 * (i % 4)) for i in range(12)])
    assert evaluate_gate1b_decision(boot_less)["verdict"] == "LESS"

    # 4) INCONCLUSIVE: ratios split widely across [0.7x, 1.8x] straddling 1.25x
    boot_inc = paired_bootstrap_median_ci(
        [math.log(r) for r in (0.95, 1.02, 1.08, 1.15, 1.20, 1.28, 1.35, 1.42, 1.50, 1.55, 1.60, 1.70)]
    )
    assert evaluate_gate1b_decision(boot_inc)["verdict"] == "INCONCLUSIVE"


def test_prereg_1b_is_locked_in_single_dedicated_commit() -> None:
    proc = subprocess.run(
        ["git", "-C", str(ROOT), "log", "--format=%H", "--", "prereg-1b.md"],
        capture_output=True,
        text=True,
        check=True,
    )
    commits = [c.strip() for c in proc.stdout.splitlines() if c.strip()]
    assert len(commits) == 1
    status = subprocess.run(
        ["git", "-C", str(ROOT), "status", "--porcelain", "--", "prereg-1b.md"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert status.stdout.strip() == ""
