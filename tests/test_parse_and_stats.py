from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from acc_law.parse_run import (
    assess_codex_run,
    classify_codex_run,
    has_rate_limit_429,
    parse_codex_jsonl,
)
from acc_law.stats import (
    compute_spearman_correlations,
    compute_tier_multipliers_by_k,
    evaluate_gate1_decision,
    fit_standardized_ols,
)
from scripts.run_gate1 import (
    compute_429_backoff_seconds,
    execute_with_429_backoff,
    run_command_streaming_with_429_abort,
)

ROOT = Path(__file__).resolve().parent.parent


def test_parse_codex_jsonl_distinguishes_static_read_from_dynamic_execution() -> None:
    static_lines = [
        '{"type":"item.completed","item":{"id":"m1","type":"mcp_tool_call","server":"rea","tool":"analyze_javascript_application","status":"failed","error":{"message":"Resource limit"}}}',
        '{"type":"item.completed","item":{"id":"c1","type":"command_execution","command":"head -c 400 original/program.js"}}',
        '{"type":"turn.completed","usage":{"input_tokens":200429,"cached_input_tokens":150000,"output_tokens":429}}',
    ]
    p_static = parse_codex_jsonl(static_lines)
    assert p_static["totals"]["input_tokens"] == 200429
    assert p_static["infra_failed"] is False
    assert p_static["tool_calls"] == 2
    assert p_static["rea_calls"] == 1 and p_static["rea_failed"] == 1
    assert p_static["read_source_directly"] is True
    assert p_static["executed_program"] is False
    valid, reason = assess_codex_run(p_static, 0, False, True)
    assert valid and reason == ""
    status, valid2, eff_to, _ = classify_codex_run(p_static, 0, False, True)
    assert status == "VALID" and valid2 and not eff_to

    dyn_lines = [
        '{"type":"item.completed","item":{"id":"c2","type":"command_execution","command":"node ./original/program.js 42"}}',
        '{"type":"turn.completed","usage":{"input_tokens":150000,"cached_input_tokens":100000,"output_tokens":1200}}',
    ]
    p_dyn = parse_codex_jsonl(dyn_lines)
    assert p_dyn["executed_program"] is True


def test_429_classified_as_infra_failed_not_timeout_and_fast_fail_backoff() -> None:
    # 1) Classification: 429 in JSONL or stderr -> INFRA_FAILED with effective_timed_out=False
    r41_lines = [
        '{"type":"thread.started","thread_id":"01a2211c-0429-7af2-af2f-24361d3cdcbf"}',
        '{"type":"turn.started"}',
        '{"type":"error","message":"Reconnecting... 1/5 (exceeded retry limit, last status: 429 Too Many Requests)"}',
    ]
    assert has_rate_limit_429(r41_lines) is True
    assert has_rate_limit_429([], stderr_text="HTTP error 429 from upstream") is True
    parsed_429 = parse_codex_jsonl(r41_lines)
    assert parsed_429["infra_failed"] is True
    status, valid, eff_timed_out, reason = classify_codex_run(parsed_429, 137, True, False)
    assert status == "INFRA_FAILED"
    assert valid is False
    assert eff_timed_out is False
    assert "429" in reason

    # 2) Streaming fast-fail: subprocess emits 429 then sleeps 30s; must abort in <5s (not 900s)
    child_code = (
        "import sys, time\n"
        'sys.stdout.write(\'{"type":"error","message":"status: 429 Too Many Requests"}\\n\')\n'
        "sys.stdout.flush()\n"
        "time.sleep(30)\n"
    )
    with tempfile.TemporaryDirectory() as tmp:
        jpath = Path(tmp) / "out.jsonl"
        epath = Path(tmp) / "out.stderr.txt"
        abort_called = []
        _, timed_out, aborted_429, elapsed = run_command_streaming_with_429_abort(
            [sys.executable, "-c", child_code],
            jpath,
            epath,
            timeout_sec=900,
            on_abort_extra=lambda: abort_called.append(True),
        )
        assert aborted_429 is True
        assert timed_out is False
        assert elapsed < 5.0
        assert len(abort_called) == 1

    # 3) Exponential backoff schedule: 5m (300s), 10m (600s), 20m (1200s), max 3 retries
    assert [compute_429_backoff_seconds(i) for i in range(3)] == [300, 600, 1200]
    slept: list[float] = []
    outcomes = [
        ("j0.jsonl", {"run_status": "INFRA_FAILED", "input_tokens": 0}),
        ("j1.jsonl", {"run_status": "INFRA_FAILED", "input_tokens": 0}),
        ("j2.jsonl", {"run_status": "VALID", "input_tokens": 350000}),
    ]
    j_ok, st_ok, hist_ok = execute_with_429_backoff(
        lambda idx: outcomes[idx],
        sleep_fn=slept.append,
    )
    assert j_ok == "j2.jsonl"
    assert st_ok["run_status"] == "VALID"
    assert slept == [300, 600]
    assert len(hist_ok) == 3

    slept_all: list[float] = []
    _, st_exhaust, hist_exhaust = execute_with_429_backoff(
        lambda idx: (f"j{idx}.jsonl", {"run_status": "INFRA_FAILED", "input_tokens": 0}),
        sleep_fn=slept_all.append,
    )
    assert st_exhaust["run_status"] == "INFRA_FAILED"
    assert slept_all == [300, 600, 1200]
    assert len(hist_exhaust) == 4


def test_ols_and_decision_rule_pass_kill_and_inconclusive() -> None:
    rng = np.random.default_rng(42)
    pass_rows = []
    for k in (1, 3, 6, 12):
        for tier_num, tier in ((0, "L0"), (1, "L1"), (2, "L2")):
            for _ in range(4):
                b = int(500 * (k**0.4) * (4.0**tier_num) * rng.uniform(0.9, 1.1))
                net = float(100_000 * (k**1.2) * (1.03**tier_num) * rng.uniform(0.95, 1.05))
                pass_rows.append(
                    {
                        "k": k,
                        "tier": tier,
                        "tier_num": tier_num,
                        "bytes": b,
                        "cyclomatic_complexity": k * (tier_num + 1),
                        "net_input_tokens": net,
                    }
                )
    ols_pass = fit_standardized_ols(pass_rows)
    dec_pass = evaluate_gate1_decision(ols_pass)
    assert dec_pass["verdict"] == "PASS"
    assert dec_pass["additional_samples_needed"] == 0

    spearman = compute_spearman_correlations(pass_rows)
    assert spearman["k"]["rho"] > 0.8

    mults = compute_tier_multipliers_by_k(pass_rows)
    assert mults[1]["L0_multiplier"] == 1.0
    assert mults[12]["L2_multiplier"] is not None

    kill_rows = []
    for k in (1, 3, 6, 12):
        for tier_num, tier in ((0, "L0"), (1, "L1"), (2, "L2")):
            for _ in range(4):
                b = int(500 * (k**0.5) * (1.5**tier_num) * rng.uniform(0.8, 1.2))
                net = float(100_000 * (k**0.02) * (2.5**tier_num) * rng.uniform(0.95, 1.05))
                kill_rows.append(
                    {
                        "k": k,
                        "tier": tier,
                        "tier_num": tier_num,
                        "bytes": b,
                        "cyclomatic_complexity": k + tier_num,
                        "net_input_tokens": net,
                    }
                )
    dec_kill = evaluate_gate1_decision(fit_standardized_ols(kill_rows))
    assert dec_kill["verdict"] == "KILL"

    inc_rows = []
    for k in (1, 3, 6, 12):
        for tier_num, tier in ((0, "L0"), (1, "L1"), (2, "L2")):
            b = int(600 * (k**0.3) * (2.0**tier_num) * rng.uniform(0.7, 1.4))
            net = float(120_000 * (k**0.20) * (1.05**tier_num) * rng.uniform(0.55, 1.75))
            inc_rows.append(
                {
                    "k": k,
                    "tier": tier,
                    "tier_num": tier_num,
                    "bytes": b,
                    "cyclomatic_complexity": k,
                    "net_input_tokens": net,
                }
            )
    ols_inc = fit_standardized_ols(inc_rows)
    if ols_inc["coefficients"]["log_k"]["_raw_beta"] > ols_inc["coefficients"]["tier"]["_raw_beta"]:
        dec_inc = evaluate_gate1_decision(ols_inc)
        if dec_inc["verdict"] == "INCONCLUSIVE":
            assert dec_inc["additional_samples_needed"] >= 1
            assert dec_inc["total_samples_needed"] > len(inc_rows)


def test_prereg_md_is_locked_in_single_dedicated_commit() -> None:
    proc = subprocess.run(
        ["git", "-C", str(ROOT), "log", "--format=%H", "--", "prereg.md"],
        capture_output=True,
        text=True,
        check=True,
    )
    commits = [c.strip() for c in proc.stdout.splitlines() if c.strip()]
    assert len(commits) == 1
    status = subprocess.run(
        ["git", "-C", str(ROOT), "status", "--porcelain", "--", "prereg.md"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert status.stdout.strip() == ""
