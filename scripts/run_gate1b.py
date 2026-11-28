"""Gate 1b Runner:
- Verifies both prereg.md and prereg-1b.md are locked in dedicated single commits
- Verifies runtime container isolation STATUS: CLEAN
- Runs 1x P smoke check (a_k3 x P) verifying token metering and 220/220 equivalence
- Runs 24 formal evaluations (6 programs x {L1, P} x 2 reps) with strict L1/P alternation
  and seeded pair order (seed=20261129), hard-capped at 10,000,000 new input tokens.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import random
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for _p in (str(ROOT), str(ROOT / "src")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from acc_law.parse_run import classify_codex_run, parse_jsonl_file
from scripts.check_isolation import run_isolation_check
from scripts.run_gate1 import (
    FORMAL_CSV_FIELDS,
    NETWORK_NAME,
    PER_RUN_TIMEOUT_SEC,
    REA_APPROVAL,
    RUNTIME_IMAGE,
    archive_redacted_answers,
    ensure_internal_network_and_relay,
    execute_with_429_backoff,
    prepare_blind_target,
    run_command_streaming_with_429_abort,
    run_equiv_in_verifier_container,
    stop_relay,
    sum_all_jsonl_tokens,
)

BUDGET_CAP_1B_INPUT_TOKENS = 10_000_000
SCHEDULE_1B_SEED = 20261129
GATE1_BASELINE_MEDIAN = 11_090


def verify_single_file_commit(filename: str) -> str:
    log_proc = subprocess.run(
        ["git", "-C", str(ROOT), "log", "--format=%H", "--", filename],
        capture_output=True,
        text=True,
        check=True,
    )
    commits = [c.strip() for c in log_proc.stdout.splitlines() if c.strip()]
    if len(commits) != 1:
        raise RuntimeError(f"{filename} must have exactly 1 commit, found {len(commits)}: {commits}")

    files_proc = subprocess.run(
        ["git", "-C", str(ROOT), "show", "--name-only", "--format=", commits[0]],
        capture_output=True,
        text=True,
        check=True,
    )
    committed_files = [f.strip() for f in files_proc.stdout.splitlines() if f.strip()]
    if committed_files != [filename]:
        raise RuntimeError(
            f"{filename} commit {commits[0]} must contain only {filename}, got {committed_files}"
        )

    status_proc = subprocess.run(
        ["git", "-C", str(ROOT), "status", "--porcelain", "--", filename],
        capture_output=True,
        text=True,
        check=True,
    )
    if status_proc.stdout.strip():
        raise RuntimeError(f"{filename} has uncommitted changes: {status_proc.stdout.strip()}")
    return commits[0]


def run_container_1b_once(
    run_tag: str,
    work_target: Path,
    prompt_text: str,
    timeout_sec: int,
    codex_home: Path,
) -> tuple[str, dict]:
    ensure_internal_network_and_relay()
    catalog_name = os.environ.get("CODEX_CATALOG_FILENAME", "model-catalog.json")
    auth_file = codex_home / "auth.json"
    catalog_file = codex_home / catalog_name
    runs_dir = ROOT / "runs_1b"
    runs_dir.mkdir(parents=True, exist_ok=True)

    started_at = datetime.now(UTC)
    ts = started_at.strftime("%Y%m%dT%H%M%S%f%z")
    jsonl_path = runs_dir / f"{ts}_{run_tag}.jsonl"
    stderr_path = jsonl_path.with_suffix(".stderr.txt")
    container_name = f"acc1b-{run_tag}-{started_at.strftime('%H%M%S%f')}"

    cmd = [
        "docker",
        "run",
        "--rm",
        "--name",
        container_name,
        "--security-opt",
        "no-new-privileges",
        "--cap-drop",
        "ALL",
        "--network",
        NETWORK_NAME,
        "--mount",
        f"type=bind,source={auth_file},target=/home/bench/.codex/auth.json,readonly",
        "--mount",
        f"type=bind,source={catalog_file},target=/home/bench/.codex/{catalog_name},readonly",
        "--mount",
        f"type=bind,source={work_target},target=/bench/targets/target",
        "-w",
        "/bench/targets/target",
        RUNTIME_IMAGE,
        "codex",
        "exec",
        "--json",
        "--skip-git-repo-check",
        "-s",
        "danger-full-access",
        "-c",
        REA_APPROVAL,
        prompt_text,
    ]

    def kill_container() -> None:
        subprocess.run(["docker", "rm", "-f", container_name], check=False, capture_output=True)

    exit_code, raw_timed_out, aborted_429, elapsed = run_command_streaming_with_429_abort(
        cmd,
        jsonl_path,
        stderr_path,
        timeout_sec,
        on_abort_extra=kill_container,
    )

    parsed = parse_jsonl_file(jsonl_path, stderr_path=stderr_path)
    if aborted_429:
        parsed["infra_failed"] = True

    answer_exists = all(
        (work_target / name).is_file() and (work_target / name).stat().st_size > 0
        for name in ("answer.py", "answer.md")
    )
    run_status, valid, effective_timed_out, invalid_reason = classify_codex_run(
        parsed, exit_code, raw_timed_out, answer_exists
    )
    totals = parsed["totals"]
    completed = parsed["completed_turns"]

    return jsonl_path.name, {
        "started_at": started_at.isoformat(timespec="seconds"),
        "input_tokens": totals["input_tokens"] if completed else 0,
        "cached_input_tokens": totals["cached_input_tokens"] if completed else 0,
        "output_tokens": totals["output_tokens"] if completed else 0,
        "completed_turns": completed,
        "elapsed_sec": round(elapsed, 3),
        "exit_code": exit_code,
        "run_status": run_status,
        "timed_out": effective_timed_out,
        "valid": valid,
        "invalid_reason": invalid_reason,
        "tool_calls": parsed["tool_calls"],
        "mcp_calls": parsed["mcp_calls"],
        "rea_calls": parsed["rea_calls"],
        "rea_failed": parsed["rea_failed"],
        "shell_commands": parsed["shell_commands"],
        "executed_program": parsed["executed_program"],
        "read_source_directly": parsed["read_source_directly"],
        "escaped_target_dir": parsed["escaped_target_dir"],
        "answer_exists": answer_exists,
    }


def build_alternating_1b_schedule(manifest_1b: dict, seed: int = SCHEDULE_1B_SEED) -> list[dict]:
    """Build 24-run schedule with strict L1/P alternation and seeded random pair ordering."""
    prog_by_id = {p["prog_id"]: p for p in manifest_1b["programs"]}
    pairs = [(pid, rep) for pid in prog_by_id for rep in (1, 2)]
    rng = random.Random(seed)
    rng.shuffle(pairs)

    units: list[dict] = []
    order = 0
    for pid, rep in pairs:
        pentry = prog_by_id[pid]
        for cond in ("L1", "P"):
            order += 1
            cinfo = pentry[cond]
            units.append(
                {
                    "schedule_order": order,
                    "prog_id": pid,
                    "family": pentry["family"],
                    "k": pentry["k"],
                    "tier": cond,
                    "tier_num": 1 if cond == "L1" else 0,
                    "replicate": rep,
                    "artifact_path": cinfo["path"],
                    "sha256": cinfo["sha256"],
                    "bytes": cinfo["bytes"],
                    "cyclomatic_complexity": cinfo["cyclomatic_complexity"],
                    "defense_score": "",
                }
            )
    return units


def load_formal_1b_rows(csv_path: Path) -> dict[int, dict]:
    if not csv_path.is_file():
        return {}
    with csv_path.open(encoding="utf-8", newline="") as f:
        return {int(r["schedule_order"]): r for r in csv.DictReader(f)}


def save_formal_1b_rows(csv_path: Path, rows_by_order: dict[int, dict]) -> None:
    ordered = [rows_by_order[k] for k in sorted(rows_by_order)]
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8", newline="\n") as f:
        writer = csv.DictWriter(f, fieldnames=FORMAL_CSV_FIELDS)
        writer.writeheader()
        writer.writerows(ordered)


def main() -> int:
    parser = argparse.ArgumentParser(description="Execute Gate 1b (P smoke + 24 alternating L1/P runs).")
    parser.add_argument("--codex-home", type=Path, default=Path(os.environ["USERPROFILE"]) / ".codex")
    parser.add_argument("--smoke-only", action="store_true")
    parser.add_argument("--budget-cap", type=int, default=BUDGET_CAP_1B_INPUT_TOKENS)
    args = parser.parse_args()

    c_prereg1 = verify_single_file_commit("prereg.md")
    c_prereg1b = verify_single_file_commit("prereg-1b.md")
    print(
        f"[Gate 1b] prereg.md={c_prereg1[:10]}, prereg-1b.md={c_prereg1b[:10]} verified immutable", flush=True
    )

    is_clean, iso_report = run_isolation_check(image=RUNTIME_IMAGE, codex_home=args.codex_home)
    if not is_clean:
        sys.stderr.write(f"Isolation self-check FAILED:\n{iso_report}\n")
        return 1
    print("[Gate 1b] Runtime container isolation check: STATUS: CLEAN", flush=True)

    manifest_1b = json.loads(
        (ROOT / "evidence" / "gate1b_variants_manifest.json").read_text(encoding="utf-8")
    )
    prompt_main = (ROOT / "prompts" / "prompt.txt").read_text(encoding="utf-8").strip()

    smoke_1b_path = ROOT / "evidence" / "gate1b_smoke.json"
    runs_1b_csv = ROOT / "evidence" / "gate1b_runs.csv"
    schedule_1b_path = ROOT / "evidence" / "gate1b_schedule.json"
    progress_1b_path = ROOT / "evidence" / "gate1b_progress.json"
    runs_1b_dir = ROOT / "runs_1b"
    runs_1b_dir.mkdir(parents=True, exist_ok=True)

    ensure_internal_network_and_relay()
    try:
        # ---- P Smoke Check (a_k3 x P x 1) ----
        if smoke_1b_path.is_file():
            smoke_data = json.loads(smoke_1b_path.read_text(encoding="utf-8"))
            if not smoke_data.get("smoke_passed"):
                raise RuntimeError("gate1b_smoke.json has smoke_passed=False")
            print(
                f"[Gate 1b Smoke] Reusing verified P smoke: in={smoke_data['smoke_run']['input_tokens']:,}, "
                f"equiv={smoke_data['smoke_run']['equiv_score']}",
                flush=True,
            )
        else:
            p_ak3 = next(p for p in manifest_1b["programs"] if p["prog_id"] == "a_k3")["P"]
            smoke_target = prepare_blind_target(
                ROOT / p_ak3["path"], expected_sha256=p_ak3["sha256"], slot="1b-smoke-a-k3-P"
            )
            print("[Gate 1b Smoke] Running 1x P smoke (a_k3 x P) ...", flush=True)
            s_jname, s_stats = run_container_1b_once(
                "smoke1b_a_k3_P", smoke_target, prompt_main, PER_RUN_TIMEOUT_SEC, args.codex_home
            )
            archive_redacted_answers(smoke_target, ROOT / "evidence" / "answers_1b" / "smoke_a_k3_P")
            eq_ok, eq_score, eq_detail = run_equiv_in_verifier_container(
                "a_k3", smoke_target, slot="1b-smoke-a-k3-P"
            )
            print(
                f"  Smoke a_k3 P: in={s_stats['input_tokens']:,} out={s_stats['output_tokens']:,} "
                f"t={s_stats['elapsed_sec']}s equiv={eq_score} ({'PASS' if eq_ok else 'FAIL'})",
                flush=True,
            )
            if not (
                s_stats["valid"]
                and s_stats["input_tokens"] > GATE1_BASELINE_MEDIAN
                and eq_ok
                and not s_stats["escaped_target_dir"]
            ):
                raise RuntimeError(f"Gate 1b P smoke failed: stats={s_stats}, equiv={eq_score} ({eq_detail})")

            smoke_data = {
                "prereg_1b_commit": c_prereg1b,
                "reused_gate1_baseline_median": GATE1_BASELINE_MEDIAN,
                "smoke_run": {
                    "prog_id": "a_k3",
                    "tier": "P",
                    "jsonl_name": s_jname,
                    "equiv_passed": eq_ok,
                    "equiv_score": eq_score,
                    **s_stats,
                },
                "smoke_passed": True,
            }
            smoke_1b_path.write_text(
                json.dumps(smoke_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
            )

        if args.smoke_only:
            return 0

        # ---- 24 Formal Runs (Alternating L1, P) ----
        schedule = build_alternating_1b_schedule(manifest_1b, seed=SCHEDULE_1B_SEED)
        schedule_1b_path.write_text(
            json.dumps(
                {"seed": SCHEDULE_1B_SEED, "total_scheduled": len(schedule), "schedule": schedule}, indent=2
            )
            + "\n",
            encoding="utf-8",
            newline="\n",
        )

        completed_rows = load_formal_1b_rows(runs_1b_csv)
        cum_input, cum_output = sum_all_jsonl_tokens(runs_1b_dir)
        stopped_early = False
        stop_place = "None (24/24 formal runs completed within 10M cap)"

        for unit in schedule:
            order = int(unit["schedule_order"])
            existing = completed_rows.get(order)
            if existing is not None and existing.get("run_status") != "INFRA_FAILED":
                continue

            if cum_input >= args.budget_cap:
                stopped_early = True
                stop_place = (
                    f"Stopped before run #{order}/{len(schedule)} ({unit['prog_id']} {unit['tier']} rep{unit['replicate']}): "
                    f"new Gate 1b input {cum_input:,} >= {args.budget_cap:,}"
                )
                print(f"[BUDGET STOP 1b] {stop_place}", flush=True)
                break

            prog_id = unit["prog_id"]
            cond = unit["tier"]
            rep = unit["replicate"]
            src_file = ROOT / unit["artifact_path"]
            base_tag = f"g1b_r{order:02d}_{prog_id}_{cond}_rep{rep}"

            print(
                f"[Gate 1b {order:02d}/{len(schedule)}] START {prog_id} {cond} rep{rep} "
                f"(k={unit['k']}, {unit['bytes']:,}B, new_cum_in={cum_input:,}) ...",
                flush=True,
            )

            attempt_targets: dict[int, Path] = {}

            def _run_attempt(
                attempt_no: int,
                *,
                _base_tag: str = base_tag,
                _src_file: Path = src_file,
                _sha256: str = unit["sha256"],
                _targets: dict[int, Path] = attempt_targets,
            ) -> tuple[str, dict]:
                nonlocal cum_input, cum_output
                atag = f"{_base_tag}_a{attempt_no}" if attempt_no > 0 else _base_tag
                wtarget = prepare_blind_target(_src_file, expected_sha256=_sha256, slot=atag)
                _targets[attempt_no] = wtarget
                jn, st = run_container_1b_once(
                    atag, wtarget, prompt_main, PER_RUN_TIMEOUT_SEC, args.codex_home
                )
                cum_input += int(st["input_tokens"])
                cum_output += int(st["output_tokens"])
                return jn, st

            jname, stats, attempts_hist = execute_with_429_backoff(
                _run_attempt,
                can_retry_fn=lambda _st: cum_input < args.budget_cap,
            )
            work_target = attempt_targets[attempts_hist[-1]["attempt"]]

            if stats["run_status"] != "INFRA_FAILED":
                archive_redacted_answers(
                    work_target,
                    ROOT / "evidence" / "answers_1b" / f"run_{order:02d}_{prog_id}_{cond}_rep{rep}",
                )
                eq_ok, eq_score, _ = run_equiv_in_verifier_container(prog_id, work_target, slot=base_tag)
            else:
                eq_ok, eq_score = False, "0/220"

            row = {
                "schedule_order": order,
                "prog_id": prog_id,
                "family": unit["family"],
                "k": unit["k"],
                "tier": cond,
                "tier_num": unit["tier_num"],
                "replicate": rep,
                "bytes": unit["bytes"],
                "cyclomatic_complexity": unit["cyclomatic_complexity"],
                "defense_score": "",
                "started_at": stats["started_at"],
                "input_tokens": stats["input_tokens"],
                "cached_input_tokens": stats["cached_input_tokens"],
                "output_tokens": stats["output_tokens"],
                "elapsed_sec": f"{stats['elapsed_sec']:.3f}",
                "exit_code": stats["exit_code"],
                "run_status": stats["run_status"],
                "timed_out": stats["timed_out"],
                "valid": stats["valid"],
                "invalid_reason": stats["invalid_reason"],
                "tool_calls": stats["tool_calls"],
                "mcp_calls": stats["mcp_calls"],
                "rea_calls": stats["rea_calls"],
                "rea_failed": stats["rea_failed"],
                "shell_commands": stats["shell_commands"],
                "executed_program": stats["executed_program"],
                "read_source_directly": stats["read_source_directly"],
                "escaped_target_dir": stats["escaped_target_dir"],
                "answer_exists": stats["answer_exists"],
                "equiv_passed": eq_ok,
                "equiv_score": eq_score,
                "jsonl_name": jname,
                "cumulative_input_tokens": cum_input,
            }
            completed_rows[order] = row
            save_formal_1b_rows(runs_1b_csv, completed_rows)

            print(
                f"[Gate 1b {order:02d}/{len(schedule)}] DONE  {prog_id} {cond} rep{rep} [{stats['run_status']}]: "
                f"in={stats['input_tokens']:,} out={stats['output_tokens']:,} t={stats['elapsed_sec']:.1f}s "
                f"tools={stats['tool_calls']} exec_prog={stats['executed_program']} "
                f"equiv={eq_score}({'PASS' if eq_ok else 'FAIL'}) new_cum_in={cum_input:,}",
                flush=True,
            )

            valid_done = sum(1 for r in completed_rows.values() if r.get("run_status") == "VALID")
            if cum_input >= args.budget_cap and valid_done < len(schedule):
                stopped_early = True
                stop_place = (
                    f"Stopped at 10M cap after run #{order}/{len(schedule)} ({prog_id} {cond} rep{rep}): "
                    f"new Gate 1b input {cum_input:,} >= {args.budget_cap:,}"
                )
                print(f"[BUDGET STOP 1b] {stop_place}", flush=True)
                break

        valid_done = sum(1 for r in completed_rows.values() if r.get("run_status") == "VALID")
        progress = {
            "status": "PARTIAL" if stopped_early or valid_done < len(schedule) else "DONE",
            "completed_formal_runs": len(completed_rows),
            "valid_formal_runs": valid_done,
            "total_scheduled_formal_runs": len(schedule),
            "new_input_tokens_all_1b": cum_input,
            "new_output_tokens_all_1b": cum_output,
            "formal_only_input_tokens_1b": sum(int(r["input_tokens"]) for r in completed_rows.values()),
            "formal_only_output_tokens_1b": sum(int(r["output_tokens"]) for r in completed_rows.values()),
            "budget_cap_input_tokens": args.budget_cap,
            "stopped_early": stopped_early,
            "stop_place": stop_place,
        }
        progress_1b_path.write_text(
            json.dumps(progress, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
        )
    finally:
        stop_relay()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
