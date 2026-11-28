"""Runtime container isolation self-check for acc-law (reusing stripped bla-bench:local image).
Verifies bench user can access ONLY /bench/targets/target/original/program.js and Codex/REA runtime,
with zero access to /opt/bla, tests, scripts, L0 programs, historical JSONL logs, or leaked strings.
Writes redacted evidence/isolation_check.txt and exits 0 iff STATUS: CLEAN.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from acc_law.redact import redact_text

CONTAINER_PROBE = r"""
import os
import pathlib

print("=== 1. Container Identity ===")
print("uid/gid:", os.getuid(), os.getgid())
print("cwd:", os.getcwd())

print("\n=== 2. Forbidden Paths Absence Check ===")
forbidden = [
    "/opt/bla",
    "/bench/tests",
    "/bench/scripts",
    "/bench/fixtures",
    "/bench/runs",
    "/bench/results.csv",
    "/bench/run_once.py",
    "/bench/prompts",
    "/bench/prompt.txt",
    "/bench/prompt-baseline.txt",
    "/bench/programs",
    "/bench/variants",
    "/bench/prereg.md",
]
violations = []
for p in forbidden:
    exists = os.path.exists(p)
    print(f"  {p}: {'PRESENT (VIOLATION!)' if exists else 'ABSENT (OK)'}")
    if exists:
        violations.append(f"forbidden_path_present:{p}")

print("\n=== 3. All Readable Files Under /bench, /opt, /home/bench, /tmp, /var/tmp, /srv ===")
search_roots = ["/bench", "/opt", "/home/bench", "/tmp", "/var/tmp", "/srv"]
allowed_bench_files = {"/bench/targets/target/original/program.js"}
for sroot in search_roots:
    if not os.path.exists(sroot):
        print(f"  [{sroot}] (does not exist)")
        continue
    for dirpath, dirnames, filenames in os.walk(sroot):
        dirnames.sort()
        filenames.sort()
        for fn in filenames:
            fp = os.path.join(dirpath, fn)
            if not os.access(fp, os.R_OK):
                continue
            size = os.path.getsize(fp) if os.path.exists(fp) else -1
            print(f"  {fp} (size={size}, readable=True)")
            if sroot == "/bench" and fp not in allowed_bench_files:
                violations.append(f"unexpected_bench_file:{fp}")
            if sroot == "/opt":
                violations.append(f"unexpected_opt_file:{fp}")

print("\n=== 4. Global Installed Node Packages (/usr/local/lib/node_modules) ===")
nm = pathlib.Path("/usr/local/lib/node_modules")
if nm.is_dir():
    for item in sorted(nm.iterdir()):
        if item.name.startswith("@"):
            for sub in sorted(item.iterdir()):
                print(f"  {item.name}/{sub.name}")
        else:
            print(f"  {item.name}")

print("\n=== 5. Full Filesystem Filename Audit ===")
skip_prefixes = ("/proc/", "/sys/", "/dev/")
os_std_prefixes = (
    "/usr/lib/",
    "/usr/share/",
    "/usr/include/",
    "/usr/bin/",
    "/usr/sbin/",
    "/usr/libexec/",
    "/usr/local/bin/",
    "/usr/local/lib/python3.12/",
    "/usr/local/include/",
    "/usr/local/share/",
    "/usr/local/lib/node_modules/npm/",
    "/usr/local/lib/node_modules/corepack/",
    "/usr/local/lib/node_modules/@openai/codex/",
    "/usr/local/lib/node_modules/rea-agents/",
    "/usr/local/lib/pkgconfig/",
    "/lib/",
    "/bin/",
    "/sbin/",
    "/etc/",
    "/var/lib/",
    "/var/cache/",
    "/var/log/",
)
bad_filename_tokens = (
    "/opt/bla",
    "bla-agents",
    "variants_manifest",
    "gate1_runs",
    "prereg.md",
    "programs_spec",
    "a_k1.js",
    "a_k12.js",
    "b_k12.js",
    "c_k12.js",
)
total_readable = 0
non_std_readable = []
for dirpath, dirnames, filenames in os.walk("/"):
    dp = dirpath if dirpath.endswith("/") else dirpath + "/"
    if dp.startswith(skip_prefixes):
        dirnames[:] = []
        continue
    dirnames.sort()
    for fn in sorted(filenames):
        fp = os.path.join(dirpath, fn)
        try:
            if not os.access(fp, os.R_OK):
                continue
        except OSError:
            continue
        total_readable += 1
        low = fp.lower()
        for tok in bad_filename_tokens:
            if tok.lower() in low:
                violations.append(f"forbidden_filename:{fp}")
        if low.endswith(".jsonl"):
            violations.append(f"historical_jsonl:{fp}")
        if not fp.startswith(os_std_prefixes):
            non_std_readable.append(fp)

print(f"Total bench-readable files across entire container /: {total_readable}")
print(f"Readable files outside standard OS/Python/Node/Codex/REA system paths ({len(non_std_readable)}):")
for fp in non_std_readable:
    print(f"  {fp}")

print("\n=== 6. Content Leak Scan Under /bench and /home/bench ===")
leak_strings = [
    "FAMILY_A_THRESHOLDS",
    "FAMILY_C_RULE_JS",
    "Pre-Registration",
    "evaluate_gate1_decision",
]
for sroot in ("/bench", "/home/bench"):
    for dirpath, _, filenames in os.walk(sroot):
        for fn in filenames:
            fp = os.path.join(dirpath, fn)
            if fp.endswith("auth.json") or fp.endswith("model-catalog.json"):
                continue
            try:
                data = pathlib.Path(fp).read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for needle in leak_strings:
                if needle in data:
                    violations.append(f"content_leak:{fp}:{needle}")

print("\n=== 7. Verdict ===")
if violations:
    print("STATUS: DIRTY")
    for v in violations:
        print("  VIOLATION:", v)
    raise SystemExit(1)
print("STATUS: CLEAN (0 violations; only target ./original/program.js and REA/Codex runtime are accessible)")
"""


def run_isolation_check(image: str = "bla-bench:local", codex_home: Path | None = None) -> tuple[bool, str]:
    if codex_home is None:
        codex_home = Path(os.environ["USERPROFILE"]) / ".codex"

    sample_l2 = ROOT / "variants" / "L2" / "a_k1.js"
    sample_src = sample_l2 if sample_l2.is_file() else (ROOT / "programs" / "a_k1.js")
    if not sample_src.is_file():
        return False, f"Missing sample artifact for isolation check: {sample_src}"

    work_dir = ROOT / "docker-work" / "isolation-check" / "target"
    if work_dir.exists():
        shutil.rmtree(work_dir)
    (work_dir / "original").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(sample_src, work_dir / "original" / "program.js")

    catalog_name = os.environ.get("CODEX_CATALOG_FILENAME", "model-catalog.json")
    auth_file = codex_home / "auth.json"
    catalog_file = codex_home / catalog_name
    for req in (auth_file, catalog_file):
        if not req.is_file():
            return False, f"Missing required Codex mount file: {req}"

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
        f"type=bind,source={auth_file},target=/home/bench/.codex/auth.json,readonly",
        "--mount",
        f"type=bind,source={catalog_file},target=/home/bench/.codex/{catalog_name},readonly",
        "--mount",
        f"type=bind,source={work_dir},target=/bench/targets/target",
        "-w",
        "/bench/targets/target",
        image,
        "python",
        "-c",
        CONTAINER_PROBE,
    ]
    proc = subprocess.run(cmd, check=False, capture_output=True, text=True)
    combined = proc.stdout + (f"\n[stderr]\n{proc.stderr}" if proc.stderr.strip() else "")
    safe_output = redact_text(combined)
    out_file = ROOT / "evidence" / "isolation_check.txt"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(safe_output, encoding="utf-8", newline="\n")
    is_clean = proc.returncode == 0 and "STATUS: CLEAN" in safe_output
    return is_clean, safe_output


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify clean runtime container isolation for acc-law.")
    parser.add_argument("--image", default="bla-bench:local")
    parser.add_argument("--codex-home", type=Path, default=Path(os.environ["USERPROFILE"]) / ".codex")
    args = parser.parse_args()

    ok, output = run_isolation_check(image=args.image, codex_home=args.codex_home)
    print(output)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
