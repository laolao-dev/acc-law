from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

from scripts.check_report_numbers import DEFAULT_STUDY_A_SNAPSHOT, verify_reports

ROOT = Path(__file__).resolve().parent.parent


def test_merged_report_and_zh_summary_numbers_match_canonical_evidence(monkeypatch) -> None:
    monkeypatch.delenv("BLA_BENCH_ROOT", raising=False)
    assert DEFAULT_STUDY_A_SNAPSHOT.is_file()
    errors = verify_reports(study_a_snapshot_path=DEFAULT_STUDY_A_SNAPSHOT)
    assert errors == [], f"Report number verification failed: {errors}"


def test_public_tree_excludes_raw_logs_and_windows_user_paths() -> None:
    tracked = subprocess.check_output(
        ["git", "-C", str(ROOT), "ls-files"],
        text=True,
    ).splitlines()
    assert not any(p.startswith(("runs/", "runs_1b/")) for p in tracked)

    win_user_path = re.compile(r"[A-Za-z]:[/\\]+" + "Users" + r"[/\\]", re.IGNORECASE)
    hits: list[str] = []
    for rel in tracked:
        if rel.endswith(".png") or rel in {"uv.lock", "tests/test_report_numbers.py"}:
            continue
        p = ROOT / rel
        if not p.is_file():
            continue
        txt = p.read_text(encoding="utf-8", errors="replace")
        for m in win_user_path.finditer(txt):
            lno = txt.count("\n", 0, m.start()) + 1
            hits.append(f"{rel}:{lno}:{m.group(0)}")
    assert hits == [], f"Local Windows user path(s) found in tracked files: {hits}"
    assert os.path.isfile(ROOT / "LICENSE")
