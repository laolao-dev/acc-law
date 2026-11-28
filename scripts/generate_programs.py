"""Generate all 12 self-written L0 Node.js CLI programs and verify 220 cases against Python reference."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from acc_law.programs_spec import (
    all_program_specs,
    build_test_inputs,
    eval_reference_py,
    generate_program_js,
    run_node_batch,
    run_node_cli_once,
)


def main() -> int:
    prog_dir = ROOT / "programs"
    prog_dir.mkdir(parents=True, exist_ok=True)

    for spec in all_program_specs():
        out_path = prog_dir / f"{spec.prog_id}.js"
        source = generate_program_js(spec)
        out_path.write_text(source, encoding="utf-8", newline="\n")

        inputs = build_test_inputs(spec)
        if len(inputs) < 200:
            raise RuntimeError(f"{spec.prog_id}: expected >=200 inputs, got {len(inputs)}")

        js_outputs = run_node_batch(out_path, inputs)
        for idx, (inp, js_out) in enumerate(zip(inputs, js_outputs, strict=True)):
            py_out = eval_reference_py(spec, inp)
            if js_out != py_out or type(js_out) is not type(py_out):
                raise RuntimeError(
                    f"{spec.prog_id} mismatch at #{idx} ({inp!r}): js={js_out!r} py={py_out!r}"
                )

        # Spot-check real CLI invocation on first 5 cases
        for idx in range(5):
            cli_out = run_node_cli_once(out_path, spec.family, inputs[idx])
            if cli_out != js_outputs[idx]:
                raise RuntimeError(
                    f"{spec.prog_id} CLI mismatch at #{idx}: cli={cli_out!r} expected={js_outputs[idx]!r}"
                )

        print(
            f"OK {spec.prog_id:6s} (family={spec.family}, k={spec.k:2d}): {out_path.stat().st_size:4d} B, {len(inputs)} cases verified"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
