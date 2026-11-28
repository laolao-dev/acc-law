"""Build Gate 1b benign padded variants (condition P) matching existing Gate 1 L1 byte sizes
within +-5%, without regenerating L1. Verifies 220-case equivalence on every P variant and
writes evidence/gate1b_variants_manifest.json.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for _p in (str(ROOT), str(ROOT / "src")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from acc_law.padding_1b import GATE1B_PROGRAMS, PADDING_SEED, generate_padded_program_js
from acc_law.programs_spec import check_js_variant_equivalence, get_program_spec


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


def main() -> int:
    gate1_manifest = json.loads((ROOT / "evidence" / "variants_manifest.json").read_text(encoding="utf-8"))
    g1_by_id = {p["prog_id"]: p for p in gate1_manifest["programs"]}

    p_dir = ROOT / "variants" / "P"
    p_dir.mkdir(parents=True, exist_ok=True)

    entries: list[dict] = []
    for prog_id in GATE1B_PROGRAMS:
        spec = get_program_spec(prog_id)
        g1_entry = g1_by_id[prog_id]
        l0_path = ROOT / "programs" / f"{prog_id}.js"
        l1_path = ROOT / "variants" / "L1" / f"{prog_id}.js"
        p_path = p_dir / f"{prog_id}.js"

        if not l1_path.is_file():
            raise FileNotFoundError(f"Missing existing Gate 1 L1 variant: {l1_path}")

        # Verify L1 was NOT regenerated (exact SHA-256 match against Gate 1 manifest)
        expected_l1_sha = g1_entry["tiers"]["L1"]["sha256"]
        actual_l1_sha = sha256_file(l1_path)
        if actual_l1_sha != expected_l1_sha:
            raise RuntimeError(
                f"L1 SHA-256 drift on {prog_id}: expected {expected_l1_sha}, got {actual_l1_sha}"
            )

        l1_bytes = int(g1_entry["tiers"]["L1"]["bytes"])
        l1_cc = int(g1_entry["tiers"]["L1"]["cyclomatic_complexity"])

        l0_src = l0_path.read_text(encoding="utf-8")
        p_src = generate_padded_program_js(
            l0_src, l1_bytes, prog_id, max_rel_diff=0.05, base_seed=PADDING_SEED
        )
        p_path.write_text(p_src, encoding="utf-8", newline="\n")

        p_metrics = measure_js_metrics(p_path)
        p_bytes = int(p_metrics["bytes"])
        rel_diff = (p_bytes - l1_bytes) / l1_bytes
        if abs(rel_diff) > 0.05:
            raise RuntimeError(
                f"{prog_id}: P bytes {p_bytes} exceeds +-5% vs L1 {l1_bytes} ({rel_diff:+.2%})"
            )

        ok, matched, total, msg = check_js_variant_equivalence(l0_path, p_path, spec)
        if not ok:
            raise RuntimeError(f"{prog_id} P variant failed 220-case equivalence: {msg}")

        entries.append(
            {
                "prog_id": prog_id,
                "family": spec.family,
                "k": spec.k,
                "L0": g1_entry["tiers"]["L0"],
                "L1": {
                    "tier_num": 1,
                    "path": f"variants/L1/{prog_id}.js",
                    "sha256": actual_l1_sha,
                    "bytes": l1_bytes,
                    "cyclomatic_complexity": l1_cc,
                    "reused_from_gate1": True,
                },
                "P": {
                    "tier_num": 0,
                    "path": f"variants/P/{prog_id}.js",
                    "sha256": sha256_file(p_path),
                    "bytes": p_bytes,
                    "cyclomatic_complexity": int(p_metrics["cyclomatic_complexity"]),
                    "rel_byte_diff_vs_L1": round(rel_diff, 5),
                    "rel_byte_diff_pct": round(rel_diff * 100.0, 2),
                    "equivalent": ok,
                    "equiv_score": f"{matched}/{total}",
                    "usable": ok,
                },
            }
        )
        print(
            f"OK {prog_id:6s} (k={spec.k:2d}) | L1={l1_bytes:6d}B (CC={l1_cc:3d}) | "
            f"P={p_bytes:6d}B (CC={p_metrics['cyclomatic_complexity']:3d}, diff={rel_diff * 100:+.2f}%) | "
            f"equiv={matched}/{total}",
            flush=True,
        )

    out_manifest = ROOT / "evidence" / "gate1b_variants_manifest.json"
    out_manifest.write_text(
        json.dumps(
            {
                "padding_seed": PADDING_SEED,
                "max_allowed_rel_byte_diff": 0.05,
                "reused_gate1_l1_obfuscator": gate1_manifest["l1_obfuscator"],
                "programs": entries,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"Wrote {out_manifest}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
