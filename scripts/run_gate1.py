"""Gate 1 Runner:
- Verifies prereg.md single-commit immutability and container isolation STATUS: CLEAN
- Manages --internal Docker network `bla-internal` + `bla-relay`
- Executes Step 4 E2E smoke (3 empty-load baselines + 1 a_k1 L0 smoke run)
- Executes Step 5 randomized formal runs (up to 72 runs, seed=20261128, timeout=900s no retry,
  hard stop once cumulative input_tokens >= 25,000,000)
- Fast-fails immediately upon detecting HTTP 429 / Too Many Requests in JSONL/stderr (marking
  run_status='INFRA_FAILED', NOT 'TIMEOUT'), backs off exponentially (5m -> 10m -> 20m, max 3),
  and supports targeted reruns of INFRA_FAILED cells under the 25M cumulative input cap.
- Streams all container stdout/stderr through chunk-aware StreamingRedactor BEFORE writing to disk.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from statistics import median
from time import monotonic
from typing import BinaryIO

ROOT = Path(__file__).resolve().parent.parent
for _p in (str(ROOT), str(ROOT / "src")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from acc_law.parse_run import (
    assess_codex_run,
    classify_codex_run,
    is_rate_limit_429_line,
    parse_jsonl_file,
)
from acc_law.programs_spec import build_test_inputs, get_program_spec
from acc_law.redact import StreamingRedactor, redact_text
from scripts.check_isolation import run_isolation_check

RUNTIME_IMAGE = "bla-bench:local"
VERIFIER_IMAGE = "bla-bench:verifier"
NETWORK_NAME = "bla-internal"
RELAY_NAME = "bla-relay"
REA_APPROVAL = 'mcp_servers.rea.default_tools_approval_mode="approve"'

BUDGET_CAP_INPUT_TOKENS = 25_000_000
PER_RUN_TIMEOUT_SEC = 900
BASELINE_TIMEOUT_SEC = 300
SCHEDULE_SEED = 20261128

BACKOFF_BASE_SEC = 300
MAX_429_BACKOFF_RETRIES = 3

FORMAL_CSV_FIELDS: tuple[str, ...] = (
    "schedule_order",
    "prog_id",
    "family",
    "k",
    "tier",
    "tier_num",
    "replicate",
    "bytes",
    "cyclomatic_complexity",
    "defense_score",
    "started_at",
    "input_tokens",
    "cached_input_tokens",
    "output_tokens",
    "elapsed_sec",
    "exit_code",
    "run_status",
    "timed_out",
    "valid",
    "invalid_reason",
    "tool_calls",
    "mcp_calls",
    "rea_calls",
    "rea_failed",
    "shell_commands",
    "executed_program",
    "read_source_directly",
    "escaped_target_dir",
    "answer_exists",
    "equiv_passed",
    "equiv_score",
    "jsonl_name",
    "cumulative_input_tokens",
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def compute_429_backoff_seconds(retry_index: int, base_sec: int = BACKOFF_BASE_SEC) -> int:
    """Compute exponential backoff seconds: 300s (5m), 600s (10m), 1200s (20m)."""
    return int(base_sec * (2**retry_index))


def execute_with_429_backoff(
    run_attempt_fn: Callable[[int], tuple[str, dict]],
    *,
    can_retry_fn: Callable[[dict], bool] | None = None,
    sleep_fn: Callable[[float], None] = time.sleep,
    base_backoff_sec: int = BACKOFF_BASE_SEC,
    max_retries: int = MAX_429_BACKOFF_RETRIES,
) -> tuple[str, dict, list[dict]]:
    """Run an attempt; if INFRA_FAILED (429), back off 5m -> 10m -> 20m (up to max_retries=3)."""
    attempts_history: list[dict] = []
    jname, stats = run_attempt_fn(0)
    attempts_history.append({"attempt": 0, "jsonl_name": jname, **stats})

    retry_idx = 0
    while stats.get("run_status") == "INFRA_FAILED" and retry_idx < max_retries:
        if can_retry_fn is not None and not can_retry_fn(stats):
            break
        wait_sec = compute_429_backoff_seconds(retry_idx, base_sec=base_backoff_sec)
        print(
            f"  [429 BACKOFF] INFRA_FAILED detected; waiting {wait_sec}s "
            f"(retry {retry_idx + 1}/{max_retries}) before retrying ...",
            flush=True,
        )
        sleep_fn(wait_sec)
        retry_idx += 1
        jname, stats = run_attempt_fn(retry_idx)
        attempts_history.append({"attempt": retry_idx, "jsonl_name": jname, **stats})

    return jname, stats, attempts_history


def verify_prereg_immutability() -> str:
    """Ensure prereg.md was committed in a dedicated single commit and has zero working-tree changes."""
    log_proc = subprocess.run(
        ["git", "-C", str(ROOT), "log", "--format=%H", "--", "prereg.md"],
        capture_output=True,
        text=True,
        check=True,
    )
    commits = [c.strip() for c in log_proc.stdout.splitlines() if c.strip()]
    if len(commits) != 1:
        raise RuntimeError(
            f"prereg.md must have exactly 1 commit before runs, found {len(commits)}: {commits}"
        )

    files_proc = subprocess.run(
        ["git", "-C", str(ROOT), "show", "--name-only", "--format=", commits[0]],
        capture_output=True,
        text=True,
        check=True,
    )
    committed_files = [f.strip() for f in files_proc.stdout.splitlines() if f.strip()]
    if committed_files != ["prereg.md"]:
        raise RuntimeError(
            f"prereg.md commit {commits[0]} must contain only prereg.md, got {committed_files}"
        )

    status_proc = subprocess.run(
        ["git", "-C", str(ROOT), "status", "--porcelain", "--", "prereg.md"],
        capture_output=True,
        text=True,
        check=True,
    )
    if status_proc.stdout.strip():
        raise RuntimeError(f"prereg.md has uncommitted modifications: {status_proc.stdout.strip()}")
    return commits[0]


def stop_relay() -> None:
    subprocess.run(["docker", "rm", "-f", RELAY_NAME], check=False, capture_output=True)


def ensure_internal_network_and_relay() -> None:
    insp = subprocess.run(
        ["docker", "network", "inspect", NETWORK_NAME], check=False, capture_output=True, text=True
    )
    if insp.returncode != 0:
        subprocess.run(
            ["docker", "network", "create", "--internal", NETWORK_NAME], check=True, capture_output=True
        )

    internal_flag = subprocess.run(
        ["docker", "network", "inspect", "-f", "{{.Internal}}", NETWORK_NAME],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    if internal_flag != "true":
        raise RuntimeError(f"Network {NETWORK_NAME} is not --internal (Internal={internal_flag!r})")

    running = subprocess.run(
        ["docker", "inspect", "-f", "{{.State.Running}}", RELAY_NAME],
        check=False,
        capture_output=True,
        text=True,
    )
    if running.returncode != 0 or running.stdout.strip() != "true":
        stop_relay()
        subprocess.run(
            [
                "docker",
                "run",
                "-d",
                "--rm",
                "--name",
                RELAY_NAME,
                "--security-opt",
                "no-new-privileges",
                "--cap-drop",
                "ALL",
                VERIFIER_IMAGE,
                "relay",
            ],
            check=True,
            capture_output=True,
        )
        subprocess.run(
            ["docker", "network", "connect", NETWORK_NAME, RELAY_NAME], check=True, capture_output=True
        )


def _pump_redacted(
    src_pipe: BinaryIO,
    dst_file: BinaryIO,
    *,
    is_stderr: bool = False,
    on_rate_limit_429: Callable[[], None] | None = None,
) -> None:
    redactor = StreamingRedactor(overlap_chars=512)
    line_tail = ""
    triggered_429 = False
    read_fn = getattr(src_pipe, "read1", src_pipe.read)
    try:
        while True:
            chunk = read_fn(4096)
            if not chunk:
                break
            if on_rate_limit_429 is not None and not triggered_429:
                decoded = chunk.decode("utf-8", errors="replace")
                combined = line_tail + decoded
                parts = combined.splitlines(keepends=True)
                line_tail = ""
                for part in parts:
                    if part.endswith(("\n", "\r")):
                        if is_rate_limit_429_line(part, is_stderr=is_stderr):
                            triggered_429 = True
                            on_rate_limit_429()
                            break
                    else:
                        line_tail = part
                        if is_rate_limit_429_line(part, is_stderr=is_stderr):
                            triggered_429 = True
                            on_rate_limit_429()
                            break

            safe = redactor.feed(chunk)
            if safe:
                dst_file.write(safe)
                dst_file.flush()
    finally:
        if (
            on_rate_limit_429 is not None
            and not triggered_429
            and line_tail
            and is_rate_limit_429_line(line_tail, is_stderr=is_stderr)
        ):
            on_rate_limit_429()
        tail = redactor.finish()
        if tail:
            dst_file.write(tail)
            dst_file.flush()


def run_command_streaming_with_429_abort(
    cmd: list[str],
    jsonl_path: Path,
    stderr_path: Path,
    timeout_sec: int,
    on_abort_extra: Callable[[], None] | None = None,
) -> tuple[int | None, bool, bool, float]:
    """Execute command streaming redacted stdout/stderr, aborting immediately on 429 / Too Many Requests.

    Returns (exit_code, timed_out, aborted_on_429, elapsed_sec).
    """
    timed_out = False
    aborted_429 = threading.Event()
    abort_lock = threading.Lock()
    exit_code: int | None = None

    with jsonl_path.open("xb") as out_f, stderr_path.open("xb") as err_f:
        t0 = monotonic()
        proc = subprocess.Popen(
            cmd,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        assert proc.stdout is not None and proc.stderr is not None

        def trigger_429_abort() -> None:
            with abort_lock:
                if aborted_429.is_set():
                    return
                aborted_429.set()
            if on_abort_extra is not None:
                on_abort_extra()
            if sys.platform == "win32":
                subprocess.run(
                    ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                    check=False,
                    capture_output=True,
                )
            proc.kill()

        t_out = threading.Thread(
            target=_pump_redacted,
            args=(proc.stdout, out_f),
            kwargs={"is_stderr": False, "on_rate_limit_429": trigger_429_abort},
            daemon=True,
        )
        t_err = threading.Thread(
            target=_pump_redacted,
            args=(proc.stderr, err_f),
            kwargs={"is_stderr": True, "on_rate_limit_429": trigger_429_abort},
            daemon=True,
        )
        t_out.start()
        t_err.start()
        try:
            exit_code = proc.wait(timeout=timeout_sec)
        except subprocess.TimeoutExpired:
            if not aborted_429.is_set():
                timed_out = True
            if on_abort_extra is not None:
                on_abort_extra()
            proc.kill()
            exit_code = proc.wait()
        t_out.join(timeout=15)
        t_err.join(timeout=15)
        elapsed = monotonic() - t0

    return exit_code, timed_out, aborted_429.is_set(), elapsed


def run_container_codex_once(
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
    runs_dir = ROOT / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)

    started_at = datetime.now(UTC)
    ts = started_at.strftime("%Y%m%dT%H%M%S%f%z")
    jsonl_path = runs_dir / f"{ts}_{run_tag}.jsonl"
    stderr_path = jsonl_path.with_suffix(".stderr.txt")
    container_name = f"acc-{run_tag}-{started_at.strftime('%H%M%S%f')}"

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


def prepare_blind_target(
    src_artifact: Path,
    expected_sha256: str | None = None,
    slot: str = "active-target",
) -> Path:
    if not src_artifact.is_file():
        raise FileNotFoundError(f"Missing artifact: {src_artifact}")
    if expected_sha256 and sha256_file(src_artifact) != expected_sha256:
        raise RuntimeError(f"SHA-256 mismatch on {src_artifact}")
    work_dir = ROOT / "docker-work" / "targets" / slot
    if work_dir.exists():
        shutil.rmtree(work_dir)
    (work_dir / "original").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src_artifact, work_dir / "original" / "program.js")
    return work_dir


def prepare_baseline_target(slot: str = "baseline-target") -> Path:
    work_dir = ROOT / "docker-work" / "targets" / slot
    if work_dir.exists():
        shutil.rmtree(work_dir)
    (work_dir / "original").mkdir(parents=True, exist_ok=True)
    (work_dir / "original" / "PLACEHOLDER.txt").write_text("baseline\n", encoding="utf-8", newline="\n")
    return work_dir


def run_equiv_in_verifier_container(
    prog_id: str,
    work_target: Path,
    slot: str = "verifier-ref",
) -> tuple[bool, str, str]:
    spec = get_program_spec(prog_id)
    orig_js = (ROOT / "programs" / f"{prog_id}.js").resolve()
    checker_script = (ROOT / "scripts" / "check_equiv_container.py").resolve()

    ref_dir = ROOT / "docker-work" / "verifier" / slot
    if ref_dir.exists():
        shutil.rmtree(ref_dir)
    ref_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(orig_js, ref_dir / "program.js")
    shutil.copyfile(checker_script, ref_dir / "check_equiv_container.py")
    (ref_dir / "inputs.json").write_text(json.dumps(build_test_inputs(spec)), encoding="utf-8", newline="\n")

    cmd = [
        "docker",
        "run",
        "--rm",
        "--network",
        "none",
        "--security-opt",
        "no-new-privileges",
        "--cap-drop",
        "ALL",
        "--mount",
        f"type=bind,source={work_target.resolve()},target=/bench/target,readonly",
        "--mount",
        f"type=bind,source={ref_dir.resolve()},target=/bench/ref,readonly",
        VERIFIER_IMAGE,
        "python",
        "/bench/ref/check_equiv_container.py",
        "--orig-js",
        "/bench/ref/program.js",
        "--answer-py",
        "/bench/target/answer.py",
        "--family",
        spec.family,
        "--inputs-json",
        "/bench/ref/inputs.json",
    ]
    proc = subprocess.run(cmd, check=False, capture_output=True, text=True)
    try:
        payload = json.loads(proc.stdout.strip().splitlines()[-1])
        return bool(payload["equiv_passed"]), str(payload["score"]), str(payload["detail"])
    except (IndexError, KeyError, TypeError, ValueError):
        err = redact_text((proc.stderr or proc.stdout or "verifier_error").strip())[:200]
        return False, "0/220", err


def archive_redacted_answers(work_target: Path, archive_subdir: Path) -> None:
    if archive_subdir.exists():
        shutil.rmtree(archive_subdir)
    archive_subdir.mkdir(parents=True, exist_ok=True)
    for fname in ("answer.py", "answer.md"):
        src = work_target / fname
        if src.is_file():
            safe_txt = redact_text(src.read_text(encoding="utf-8", errors="replace"))
            (archive_subdir / fname).write_text(safe_txt, encoding="utf-8", newline="\n")


def build_locked_schedule(manifest: dict) -> list[dict]:
    units: list[dict] = []
    for prog in manifest["programs"]:
        for tier in ("L0", "L1", "L2"):
            tinfo = prog["tiers"][tier]
            if not tinfo.get("usable"):
                continue
            for rep in (1, 2):
                units.append(
                    {
                        "prog_id": prog["prog_id"],
                        "family": prog["family"],
                        "k": prog["k"],
                        "tier": tier,
                        "tier_num": tinfo["tier_num"],
                        "replicate": rep,
                        "artifact_path": tinfo["path"],
                        "sha256": tinfo["sha256"],
                        "bytes": tinfo["bytes"],
                        "cyclomatic_complexity": tinfo["cyclomatic_complexity"],
                        "defense_score": tinfo.get("defense_score", ""),
                    }
                )
    rng = random.Random(SCHEDULE_SEED)
    rng.shuffle(units)
    for idx, item in enumerate(units, start=1):
        item["schedule_order"] = idx
    return units


def load_and_reclassify_formal_rows(csv_path: Path) -> tuple[dict[int, dict], list[dict]]:
    """Load existing rows from gate1_runs.csv and reclassify any 429 / Too Many Requests runs
    as INFRA_FAILED (with timed_out=False). Returns (rows_by_order, newly_detected_infra_rows).
    """
    if not csv_path.is_file():
        return {}, []
    runs_dir = ROOT / "runs"
    rows_by_order: dict[int, dict] = {}
    infra_detected: list[dict] = []
    with csv_path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            order = int(row["schedule_order"])
            jpath = runs_dir / row["jsonl_name"]
            if jpath.is_file():
                parsed = parse_jsonl_file(jpath)
                raw_exit = (
                    int(row["exit_code"]) if str(row.get("exit_code", "")).lstrip("-").isdigit() else None
                )
                raw_to = row.get("timed_out") == "True"
                ans_ok = row.get("answer_exists") == "True"
                status, valid, eff_to, reason = classify_codex_run(parsed, raw_exit, raw_to, ans_ok)
                row["run_status"] = status
                row["valid"] = str(valid)
                row["timed_out"] = str(eff_to)
                row["invalid_reason"] = reason
            elif "run_status" not in row or not row["run_status"]:
                if row.get("valid") == "True":
                    row["run_status"] = "VALID"
                elif row.get("timed_out") == "True":
                    row["run_status"] = "TIMEOUT"
                else:
                    row["run_status"] = "INVALID"

            if row["run_status"] == "INFRA_FAILED":
                infra_detected.append(dict(row))
            rows_by_order[order] = row
    return rows_by_order, infra_detected


def save_formal_rows(csv_path: Path, rows_by_order: dict[int, dict]) -> None:
    ordered = [rows_by_order[k] for k in sorted(rows_by_order)]
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8", newline="\n") as f:
        writer = csv.DictWriter(f, fieldnames=FORMAL_CSV_FIELDS)
        writer.writeheader()
        writer.writerows(ordered)


def sum_all_jsonl_tokens(runs_dir: Path) -> tuple[int, int]:
    """Sum metered input_tokens and output_tokens across every JSONL log in runs/."""
    total_in = 0
    total_out = 0
    if not runs_dir.is_dir():
        return 0, 0
    for jfile in sorted(runs_dir.glob("*.jsonl")):
        parsed = parse_jsonl_file(jfile)
        if parsed["completed_turns"] >= 1:
            total_in += int(parsed["totals"]["input_tokens"])
            total_out += int(parsed["totals"]["output_tokens"])
    return total_in, total_out


def main() -> int:
    parser = argparse.ArgumentParser(description="Execute Gate 1 Kill Test (smoke + randomized full runs).")
    parser.add_argument("--codex-home", type=Path, default=Path(os.environ["USERPROFILE"]) / ".codex")
    parser.add_argument("--smoke-only", action="store_true")
    parser.add_argument("--max-formal-runs", type=int, default=None)
    parser.add_argument("--budget-cap", type=int, default=BUDGET_CAP_INPUT_TOKENS)
    args = parser.parse_args()

    prereg_commit = verify_prereg_immutability()
    print(f"[Gate 1] prereg.md locked at dedicated commit {prereg_commit[:12]}", flush=True)

    is_clean, iso_report = run_isolation_check(image=RUNTIME_IMAGE, codex_home=args.codex_home)
    if not is_clean:
        sys.stderr.write(f"Isolation self-check FAILED:\n{iso_report}\n")
        return 1
    print("[Gate 1] Runtime container isolation check: STATUS: CLEAN", flush=True)

    manifest_path = ROOT / "evidence" / "variants_manifest.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Missing {manifest_path}; run scripts/build_variants.py first")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    prompt_main = (ROOT / "prompts" / "prompt.txt").read_text(encoding="utf-8").strip()
    prompt_base = (ROOT / "prompts" / "prompt-baseline.txt").read_text(encoding="utf-8").strip()

    smoke_json_path = ROOT / "evidence" / "baseline_and_smoke.json"
    formal_csv_path = ROOT / "evidence" / "gate1_runs.csv"
    schedule_json_path = ROOT / "evidence" / "gate1_schedule.json"
    progress_json_path = ROOT / "evidence" / "gate1_progress.json"
    infra_report_path = ROOT / "evidence" / "gate1_infra_failed_report.json"

    ensure_internal_network_and_relay()
    try:
        # ---- Step 4: 3 Empty-Load Baselines + 1 Program x L0 x 1 Smoke ----
        if smoke_json_path.is_file():
            smoke_data = json.loads(smoke_json_path.read_text(encoding="utf-8"))
            if not smoke_data.get("smoke_passed"):
                raise RuntimeError(
                    "Existing baseline_and_smoke.json has smoke_passed=False; inspect before continuing"
                )
            print(
                f"[Step 4] Reusing verified baseline & smoke: baseline_median={smoke_data['baseline_median_input_tokens']:,}, "
                f"smoke_equiv={smoke_data['smoke_run']['equiv_score']}",
                flush=True,
            )
        else:
            runs_dir = ROOT / "runs"
            runs_dir.mkdir(parents=True, exist_ok=True)
            print("[Step 4] Checking / running 3 empty-load baselines ...", flush=True)
            baselines: list[dict] = []
            for b_idx in range(1, 4):
                existing_b = sorted(runs_dir.glob(f"*_baseline_{b_idx}.jsonl"))
                if existing_b:
                    bp = existing_b[-1]
                    parsed_b = parse_jsonl_file(bp)
                    valid_b, reason_b = assess_codex_run(parsed_b, 0, False, False)
                    stats = {
                        "started_at": bp.name.split("_")[0],
                        "input_tokens": parsed_b["totals"]["input_tokens"],
                        "cached_input_tokens": parsed_b["totals"]["cached_input_tokens"],
                        "output_tokens": parsed_b["totals"]["output_tokens"],
                        "completed_turns": parsed_b["completed_turns"],
                        "elapsed_sec": 0.0,
                        "exit_code": 0,
                        "run_status": "VALID" if valid_b else "INVALID",
                        "timed_out": False,
                        "valid": valid_b,
                        "invalid_reason": reason_b,
                        "tool_calls": parsed_b["tool_calls"],
                        "mcp_calls": parsed_b["mcp_calls"],
                        "rea_calls": parsed_b["rea_calls"],
                        "rea_failed": parsed_b["rea_failed"],
                        "shell_commands": parsed_b["shell_commands"],
                        "executed_program": parsed_b["executed_program"],
                        "read_source_directly": parsed_b["read_source_directly"],
                        "escaped_target_dir": parsed_b["escaped_target_dir"],
                        "answer_exists": False,
                    }
                    jname = bp.name
                else:
                    b_dir = prepare_baseline_target(slot=f"baseline-{b_idx}")
                    jname, stats = run_container_codex_once(
                        f"baseline_{b_idx}", b_dir, prompt_base, BASELINE_TIMEOUT_SEC, args.codex_home
                    )
                if not stats["valid"] or stats["input_tokens"] <= 0 or stats["tool_calls"] != 0:
                    raise RuntimeError(f"Baseline {b_idx} invalid: {stats}")
                baselines.append({"run": b_idx, "jsonl_name": jname, **stats})

            base_med = int(median([b["input_tokens"] for b in baselines]))
            a_k1_l0 = next(p for p in manifest["programs"] if p["prog_id"] == "a_k1")["tiers"]["L0"]
            smoke_target = prepare_blind_target(
                ROOT / a_k1_l0["path"], expected_sha256=a_k1_l0["sha256"], slot="smoke-a-k1"
            )
            s_jname, s_stats = run_container_codex_once(
                "smoke_a_k1_L0", smoke_target, prompt_main, PER_RUN_TIMEOUT_SEC, args.codex_home
            )
            saved_smoke_ans = ROOT / "evidence" / "answers" / "smoke_a_k1_L0"
            archive_redacted_answers(smoke_target, saved_smoke_ans)
            eq_ok, eq_score, eq_detail = run_equiv_in_verifier_container(
                "a_k1", smoke_target, slot="smoke-a-k1"
            )
            if not (
                s_stats["valid"]
                and s_stats["input_tokens"] > base_med
                and eq_ok
                and not s_stats["escaped_target_dir"]
            ):
                raise RuntimeError(f"E2E smoke check failed: stats={s_stats}, equiv={eq_score} ({eq_detail})")

            smoke_data = {
                "prereg_commit": prereg_commit,
                "isolation_status": "CLEAN",
                "baselines": baselines,
                "baseline_inputs": [b["input_tokens"] for b in baselines],
                "baseline_median_input_tokens": base_med,
                "smoke_run": {
                    "prog_id": "a_k1",
                    "tier": "L0",
                    "jsonl_name": s_jname,
                    "equiv_passed": eq_ok,
                    "equiv_score": eq_score,
                    "equiv_detail": eq_detail,
                    **s_stats,
                },
                "pre_formal_input_tokens": sum(b["input_tokens"] for b in baselines)
                + s_stats["input_tokens"],
                "pre_formal_output_tokens": sum(b["output_tokens"] for b in baselines)
                + s_stats["output_tokens"],
                "smoke_passed": True,
            }
            smoke_json_path.write_text(
                json.dumps(smoke_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
            )

        if args.smoke_only:
            return 0

        # ---- Step 5: Randomized Formal Schedule + Reclassification & Rerun of INFRA_FAILED ----
        schedule = build_locked_schedule(manifest)
        schedule_json_path.write_text(
            json.dumps(
                {"seed": SCHEDULE_SEED, "total_scheduled": len(schedule), "schedule": schedule}, indent=2
            )
            + "\n",
            encoding="utf-8",
            newline="\n",
        )

        completed_rows, current_infra_rows = load_and_reclassify_formal_rows(formal_csv_path)
        if completed_rows:
            save_formal_rows(formal_csv_path, completed_rows)

        # Load or initialize permanent INFRA_FAILED audit report
        if infra_report_path.is_file():
            infra_report = json.loads(infra_report_path.read_text(encoding="utf-8"))
        else:
            infra_report = {
                "criterion": "JSONL error/item or stderr contains 429 or 'Too Many Requests' -> INFRA_FAILED (timed_out=False)",
                "initial_infra_failed_count": len(current_infra_rows),
                "initial_infra_failed_cells": [
                    {
                        "schedule_order": int(r["schedule_order"]),
                        "prog_id": r["prog_id"],
                        "family": r["family"],
                        "k": int(r["k"]),
                        "tier": r["tier"],
                        "replicate": int(r["replicate"]),
                        "initial_jsonl_name": r["jsonl_name"],
                        "initial_started_at": r["started_at"],
                    }
                    for r in sorted(current_infra_rows, key=lambda x: int(x["schedule_order"]))
                ],
                "rerun_records": [],
            }
            infra_report_path.write_text(
                json.dumps(infra_report, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
                newline="\n",
            )

        runs_dir = ROOT / "runs"
        cum_input, cum_output = sum_all_jsonl_tokens(runs_dir)
        stop_place = f"Completed all {len(schedule)}/{len(schedule)} formal runs (within 25M cap)"

        limit_count = args.max_formal_runs if args.max_formal_runs is not None else len(schedule)
        for unit in schedule[:limit_count]:
            order = int(unit["schedule_order"])
            existing_row = completed_rows.get(order)
            is_rerun = False
            if existing_row is not None:
                if existing_row.get("run_status") != "INFRA_FAILED":
                    continue
                is_rerun = True

            if cum_input >= args.budget_cap:
                stop_place = (
                    f"Stopped before {'rerun of ' if is_rerun else ''}scheduled cell "
                    f"#{order}/{len(schedule)} ({unit['prog_id']} {unit['tier']} rep{unit['replicate']}): "
                    f"cumulative input {cum_input:,} >= {args.budget_cap:,}"
                )
                print(f"[BUDGET STOP] {stop_place}", flush=True)
                break

            prog_id = unit["prog_id"]
            tier = unit["tier"]
            rep = unit["replicate"]
            src_file = ROOT / unit["artifact_path"]
            prefix = "rerun_r" if is_rerun else "r"
            base_tag = f"{prefix}{order:02d}_{prog_id}_{tier}_rep{rep}"

            print(
                f"[{order:02d}/{len(schedule)}] {'RERUN INFRA_FAILED' if is_rerun else 'START'} "
                f"{prog_id} {tier} rep{rep} (k={unit['k']}, {unit['bytes']:,}B, cum_in={cum_input:,}) ...",
                flush=True,
            )

            attempt_work_targets: dict[int, Path] = {}

            def _run_one_attempt(
                attempt_no: int,
                *,
                _base_tag: str = base_tag,
                _is_rerun: bool = is_rerun,
                _src_file: Path = src_file,
                _sha256: str = unit["sha256"],
                _targets: dict[int, Path] = attempt_work_targets,
            ) -> tuple[str, dict]:
                nonlocal cum_input, cum_output
                atag = f"{_base_tag}_a{attempt_no}" if _is_rerun or attempt_no > 0 else _base_tag
                wtarget = prepare_blind_target(_src_file, expected_sha256=_sha256, slot=atag)
                _targets[attempt_no] = wtarget
                jn, st = run_container_codex_once(
                    atag, wtarget, prompt_main, PER_RUN_TIMEOUT_SEC, args.codex_home
                )
                cum_input += int(st["input_tokens"])
                cum_output += int(st["output_tokens"])
                return jn, st

            jname, stats, attempts_hist = execute_with_429_backoff(
                _run_one_attempt,
                can_retry_fn=lambda _st: cum_input < args.budget_cap,
            )
            final_attempt_no = attempts_hist[-1]["attempt"]
            work_target = attempt_work_targets[final_attempt_no]

            if stats["run_status"] != "INFRA_FAILED":
                archive_redacted_answers(
                    work_target, ROOT / "evidence" / "answers" / f"run_{order:02d}_{prog_id}_{tier}_rep{rep}"
                )
                eq_ok, eq_score, _ = run_equiv_in_verifier_container(prog_id, work_target, slot=base_tag)
            else:
                eq_ok, eq_score = False, "0/220"

            row = {
                "schedule_order": order,
                "prog_id": prog_id,
                "family": unit["family"],
                "k": unit["k"],
                "tier": tier,
                "tier_num": unit["tier_num"],
                "replicate": rep,
                "bytes": unit["bytes"],
                "cyclomatic_complexity": unit["cyclomatic_complexity"],
                "defense_score": unit["defense_score"],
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
            save_formal_rows(formal_csv_path, completed_rows)

            if is_rerun:
                infra_report["rerun_records"] = [
                    r for r in infra_report["rerun_records"] if int(r["schedule_order"]) != order
                ]
                infra_report["rerun_records"].append(
                    {
                        "schedule_order": order,
                        "prog_id": prog_id,
                        "tier": tier,
                        "replicate": rep,
                        "attempts": len(attempts_hist),
                        "final_run_status": stats["run_status"],
                        "input_tokens": stats["input_tokens"],
                        "output_tokens": stats["output_tokens"],
                        "elapsed_sec": stats["elapsed_sec"],
                        "equiv_passed": eq_ok,
                        "equiv_score": eq_score,
                        "jsonl_name": jname,
                    }
                )
                infra_report_path.write_text(
                    json.dumps(infra_report, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                    newline="\n",
                )

            print(
                f"[{order:02d}/{len(schedule)}] DONE  {prog_id} {tier} rep{rep} [{stats['run_status']}]: "
                f"in={stats['input_tokens']:,} out={stats['output_tokens']:,} t={stats['elapsed_sec']:.1f}s "
                f"tools={stats['tool_calls']} exec_prog={stats['executed_program']} "
                f"equiv={eq_score}({'PASS' if eq_ok else 'FAIL'}) cum_in={cum_input:,}",
                flush=True,
            )

            remaining_infra = [
                {
                    "schedule_order": int(r["schedule_order"]),
                    "prog_id": r["prog_id"],
                    "tier": r["tier"],
                    "replicate": int(r["replicate"]),
                }
                for r in sorted(completed_rows.values(), key=lambda x: int(x["schedule_order"]))
                if r.get("run_status") == "INFRA_FAILED"
            ]

            if cum_input >= args.budget_cap and remaining_infra:
                stop_place = (
                    f"Stopped at 25M cap after cell #{order}/{len(schedule)} ({prog_id} {tier} rep{rep}): "
                    f"cumulative input {cum_input:,} >= {args.budget_cap:,}; "
                    f"{len(remaining_infra)} INFRA_FAILED cell(s) unrerun"
                )
                print(f"[BUDGET STOP] {stop_place}", flush=True)
                _write_progress(
                    progress_json_path,
                    completed_rows,
                    schedule,
                    cum_input,
                    cum_output,
                    args.budget_cap,
                    order,
                    stop_place,
                    remaining_infra,
                )
                break

            _write_progress(
                progress_json_path,
                completed_rows,
                schedule,
                cum_input,
                cum_output,
                args.budget_cap,
                order,
                stop_place,
                remaining_infra,
            )

        remaining_infra = [
            {
                "schedule_order": int(r["schedule_order"]),
                "prog_id": r["prog_id"],
                "tier": r["tier"],
                "replicate": int(r["replicate"]),
            }
            for r in sorted(completed_rows.values(), key=lambda x: int(x["schedule_order"]))
            if r.get("run_status") == "INFRA_FAILED"
        ]
        if not remaining_infra and len(completed_rows) == len(schedule):
            stop_place = (
                f"All 72/72 formal cells completed cleanly after INFRA_FAILED reruns "
                f"(cumulative input {cum_input:,})"
            )
        infra_report["remaining_unrecovered_cells"] = remaining_infra
        infra_report["recovered_count"] = sum(
            1 for r in infra_report["rerun_records"] if r["final_run_status"] == "VALID"
        )
        infra_report_path.write_text(
            json.dumps(infra_report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        _write_progress(
            progress_json_path,
            completed_rows,
            schedule,
            cum_input,
            cum_output,
            args.budget_cap,
            max(completed_rows) if completed_rows else 0,
            stop_place,
            remaining_infra,
        )
    finally:
        stop_relay()

    return 0


def _write_progress(
    progress_json_path: Path,
    completed_rows: dict[int, dict],
    schedule: list[dict],
    cum_input: int,
    cum_output: int,
    budget_cap: int,
    last_order: int,
    stop_place: str,
    remaining_infra: list[dict],
) -> None:
    valid_count = sum(1 for r in completed_rows.values() if r.get("run_status") == "VALID")
    payload = {
        "completed_formal_runs": len(completed_rows),
        "valid_formal_runs": valid_count,
        "remaining_infra_failed_runs": len(remaining_infra),
        "remaining_infra_failed_cells": remaining_infra,
        "total_scheduled_formal_runs": len(schedule),
        "cumulative_input_tokens_all": cum_input,
        "cumulative_output_tokens_all": cum_output,
        "formal_only_input_tokens": sum(int(r["input_tokens"]) for r in completed_rows.values()),
        "formal_only_output_tokens": sum(int(r["output_tokens"]) for r in completed_rows.values()),
        "budget_cap_input_tokens": budget_cap,
        "last_completed_order": last_order,
        "stop_place": stop_place,
    }
    progress_json_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )


if __name__ == "__main__":
    raise SystemExit(main())
