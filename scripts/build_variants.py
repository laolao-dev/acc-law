"""Build L0, L1 (javascript-obfuscator highest preset), and L2 (BLA v3.6.0 bankrupt) variants,
measure bytes and AST McCabe cyclomatic complexity, verify >=200-case equivalence, and write
evidence/variants_manifest.json.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from acc_law.programs_spec import all_program_specs, check_js_variant_equivalence

VERIFIER_IMAGE = "bla-bench:verifier"
BLA_EXPECTED_COMMIT = "8dcf9858f5c931e26c4d3526b29c8e10a97ec17f"
BLA_INTENSITY = "bankrupt"
BLA_SEED = "acc-law-gate1-v1"

L1_OPTIONS = {
    "optionsPreset": "high-obfuscation",
    "target": "node",
    "debugProtectionInterval": 0,
    "seed": 20261128,
}

L1_OBFUSCATE_SNIPPET = r"""
const fs = require("node:fs");
const JavaScriptObfuscator = require("javascript-obfuscator");
const src = fs.readFileSync(process.argv[1], "utf8");
const opts = JSON.parse(process.argv[3]);
const result = JavaScriptObfuscator.obfuscate(src, opts);
fs.writeFileSync(process.argv[2], result.getObfuscatedCode(), "utf8");
"""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def measure_js_metrics(js_path: Path) -> dict[str, int]:
    proc = subprocess.run(
        ["node", str(ROOT / "scripts" / "compute_complexity.mjs"), str(js_path.resolve())],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)


def obfuscate_l1(src_js: Path, dst_js: Path) -> None:
    dst_js.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "node",
            "-e",
            L1_OBFUSCATE_SNIPPET,
            str(src_js.resolve()),
            str(dst_js.resolve()),
            json.dumps(L1_OPTIONS),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )


def harden_all_l2_in_verifier(programs_dir: Path, l2_dir: Path) -> dict[str, dict]:
    """Run BLA v3.6.0 defend inside offline bla-bench:verifier container for all 12 programs."""
    l2_dir.mkdir(parents=True, exist_ok=True)
    container_script = f"""
import json, subprocess, sys
from pathlib import Path

bla_dir = Path('/opt/bla')
head = subprocess.run(['git', '-C', str(bla_dir), 'rev-parse', 'HEAD'], capture_output=True, text=True, check=True).stdout.strip()
if head != {BLA_EXPECTED_COMMIT!r}:
    raise RuntimeError(f'BLA commit mismatch: {{head}}')
pkg_ver = json.loads((bla_dir / 'package.json').read_text(encoding='utf-8'))['version']

in_dir = Path('/bench/in-programs')
out_dir = Path('/bench/out-l2')
reports = {{'_meta': {{'bla_commit': head, 'bla_version': pkg_ver}}}}

for src in sorted(in_dir.glob('*.js')):
    dst = out_dir / src.name
    if dst.exists():
        dst.unlink()
    cmd = [
        'node', str(bla_dir / 'dist' / 'cli.js'),
        'defend', str(src), '-o', str(dst),
        '--intensity', {BLA_INTENSITY!r},
        '--seed', {BLA_SEED!r},
        '--json',
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        reports[src.stem] = {{'ok': False, 'error': (proc.stderr or proc.stdout).strip()}}
        continue
    rep = json.loads(proc.stdout)
    reports[src.stem] = {{
        'ok': bool(rep.get('overallSuccess')),
        'defense_score': rep['verification']['defenseScore'],
        'defense_score_raw': rep['verification'].get('defenseScoreRaw'),
        'token_amplification_factor': rep['exhaustionSummary']['tokenAmplificationFactor'],
        'obligation_graph_expansion_factor': rep['verification'].get('obligationGraphExpansionFactor'),
        'rea_budgets_tripped': rep['exhaustionSummary']['reaBudgetsTripped'],
    }}

print(json.dumps(reports))
"""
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
        f"type=bind,source={programs_dir.resolve()},target=/bench/in-programs,readonly",
        "--mount",
        f"type=bind,source={l2_dir.resolve()},target=/bench/out-l2",
        VERIFIER_IMAGE,
        "python",
        "-c",
        container_script,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(proc.stdout)


def main() -> int:
    programs_dir = ROOT / "programs"
    l1_dir = ROOT / "variants" / "L1"
    l2_dir = ROOT / "variants" / "L2"
    evidence_dir = ROOT / "evidence"
    evidence_dir.mkdir(parents=True, exist_ok=True)

    jso_pkg = json.loads(
        (ROOT / "node_modules" / "javascript-obfuscator" / "package.json").read_text(encoding="utf-8")
    )
    jso_version = jso_pkg["version"]

    print("== Generating L2 (BLA bankrupt) variants in offline verifier container ==", flush=True)
    bla_reports = harden_all_l2_in_verifier(programs_dir, l2_dir)
    bla_meta = bla_reports.pop("_meta")

    manifest_entries: list[dict] = []
    dropped_variants: list[dict] = []

    for spec in all_program_specs():
        l0_path = programs_dir / f"{spec.prog_id}.js"
        l1_path = l1_dir / f"{spec.prog_id}.js"
        l2_path = l2_dir / f"{spec.prog_id}.js"

        # L0 metrics & self-check
        l0_metrics = measure_js_metrics(l0_path)
        l0_ok, l0_matched, l0_total, l0_msg = check_js_variant_equivalence(l0_path, l0_path, spec)
        if not l0_ok:
            raise RuntimeError(f"L0 self-check failed for {spec.prog_id}: {l0_msg}")

        # L1 obfuscate + equivalence check
        obfuscate_l1(l0_path, l1_path)
        l1_metrics = measure_js_metrics(l1_path)
        l1_ok, l1_matched, l1_total, l1_msg = check_js_variant_equivalence(l0_path, l1_path, spec)
        if not l1_ok:
            dropped_variants.append({"prog_id": spec.prog_id, "tier": "L1", "reason": l1_msg})

        # L2 check + equivalence check
        b_rep = bla_reports.get(spec.prog_id, {"ok": False, "error": "missing BLA report"})
        if b_rep.get("ok") and l2_path.is_file():
            l2_metrics = measure_js_metrics(l2_path)
            l2_ok, l2_matched, l2_total, l2_msg = check_js_variant_equivalence(l0_path, l2_path, spec)
        else:
            l2_metrics = {"bytes": 0, "cyclomatic_complexity": 0}
            l2_ok, l2_matched, l2_total, l2_msg = False, 0, l0_total, b_rep.get("error", "BLA defend failed")
        if not l2_ok:
            dropped_variants.append({"prog_id": spec.prog_id, "tier": "L2", "reason": l2_msg})

        entry = {
            "prog_id": spec.prog_id,
            "family": spec.family,
            "k": spec.k,
            "description": spec.description,
            "test_case_count": l0_total,
            "tiers": {
                "L0": {
                    "tier_num": 0,
                    "path": f"programs/{spec.prog_id}.js",
                    "sha256": sha256_file(l0_path),
                    "bytes": l0_metrics["bytes"],
                    "cyclomatic_complexity": l0_metrics["cyclomatic_complexity"],
                    "equivalent": l0_ok,
                    "equiv_score": f"{l0_matched}/{l0_total}",
                    "usable": l0_ok,
                    "note": l0_msg,
                },
                "L1": {
                    "tier_num": 1,
                    "path": f"variants/L1/{spec.prog_id}.js",
                    "sha256": sha256_file(l1_path) if l1_path.is_file() else "",
                    "bytes": l1_metrics["bytes"],
                    "cyclomatic_complexity": l1_metrics["cyclomatic_complexity"],
                    "equivalent": l1_ok,
                    "equiv_score": f"{l1_matched}/{l1_total}",
                    "usable": l1_ok,
                    "note": l1_msg,
                },
                "L2": {
                    "tier_num": 2,
                    "path": f"variants/L2/{spec.prog_id}.js",
                    "sha256": sha256_file(l2_path) if l2_path.is_file() else "",
                    "bytes": l2_metrics["bytes"],
                    "cyclomatic_complexity": l2_metrics["cyclomatic_complexity"],
                    "equivalent": l2_ok,
                    "equiv_score": f"{l2_matched}/{l2_total}",
                    "usable": l2_ok,
                    "defense_score": b_rep.get("defense_score"),
                    "defense_score_raw": b_rep.get("defense_score_raw"),
                    "bla_modeled_token_multiplier": b_rep.get("token_amplification_factor"),
                    "obligation_graph_expansion_factor": b_rep.get("obligation_graph_expansion_factor"),
                    "rea_budgets_tripped": b_rep.get("rea_budgets_tripped", []),
                    "note": l2_msg,
                },
            },
        }
        manifest_entries.append(entry)
        print(
            f"{spec.prog_id:6s} (k={spec.k:2d}) | "
            f"L0: {l0_metrics['bytes']:4d}B CC={l0_metrics['cyclomatic_complexity']:2d} ({l0_matched}/{l0_total}) | "
            f"L1: {l1_metrics['bytes']:6d}B CC={l1_metrics['cyclomatic_complexity']:4d} ({l1_matched}/{l1_total}, ok={l1_ok}) | "
            f"L2: {l2_metrics['bytes']:6d}B CC={l2_metrics['cyclomatic_complexity']:4d} score={b_rep.get('defense_score')} ({l2_matched}/{l2_total}, ok={l2_ok})",
            flush=True,
        )

    manifest = {
        "l1_obfuscator": {
            "package": "javascript-obfuscator",
            "version": jso_version,
            "options": L1_OPTIONS,
        },
        "l2_obfuscator": {
            "repo": "https://github.com/qybaihe/bla",
            "version": bla_meta["bla_version"],
            "commit": bla_meta["bla_commit"],
            "intensity": BLA_INTENSITY,
            "seed": BLA_SEED,
            "command_template": (
                f"node /opt/bla/dist/cli.js defend <input> -o <output> --intensity {BLA_INTENSITY} --seed {BLA_SEED} --json"
            ),
        },
        "dropped_variants": dropped_variants,
        "programs": manifest_entries,
    }

    out_manifest = evidence_dir / "variants_manifest.json"
    out_manifest.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    print(f"Wrote {out_manifest} (dropped_variants={len(dropped_variants)})", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
