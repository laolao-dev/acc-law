from __future__ import annotations

import tempfile
from pathlib import Path

from acc_law.programs_spec import (
    all_program_specs,
    build_test_inputs,
    check_js_variant_equivalence,
    check_python_answer_equivalence,
    eval_reference_py,
    generate_program_js,
)


def test_all_12_programs_have_at_least_200_cases_and_match_reference() -> None:
    specs = all_program_specs()
    assert len(specs) == 12
    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp)
        for spec in specs:
            inputs = build_test_inputs(spec)
            assert len(inputs) >= 200
            js_path = tdir / f"{spec.prog_id}.js"
            js_src = generate_program_js(spec)
            assert "eval(" not in js_src
            assert "Function(" not in js_src
            js_path.write_text(js_src, encoding="utf-8")

            ok, matched, total, msg = check_js_variant_equivalence(js_path, js_path, spec, cli_spot_checks=4)
            assert ok, f"{spec.prog_id} failed self-equivalence: {msg}"
            assert matched == total == len(inputs)


def test_python_answer_equivalence_accepts_true_impl_and_rejects_wrong_impl() -> None:
    specs = {s.prog_id: s for s in all_program_specs()}
    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp)
        for pid in ("a_k3", "b_k3", "c_k3"):
            spec = specs[pid]
            orig_js = tdir / f"{pid}.js"
            orig_js.write_text(generate_program_js(spec), encoding="utf-8")

            good_py = tdir / f"{pid}_good.py"
            good_py.write_text(
                "from acc_law.programs_spec import eval_reference_py, get_program_spec\n"
                f"_SPEC = get_program_spec({pid!r})\n"
                "def solve(x):\n"
                "    return eval_reference_py(_SPEC, x)\n",
                encoding="utf-8",
            )
            # Note: python -I isolates sys.path, so test with standalone pure-Python good/bad answers for a_k3.
            if pid == "a_k3":
                standalone_good = (
                    "def solve(x: int) -> int:\n"
                    "    n = int(x)\n"
                    "    if n < -25:\n"
                    "        return 3 * n - 7\n"
                    "    if n < 30:\n"
                    "        return 4 * abs(n + 95) - n + 19\n"
                    "    return (n + 75) * (n + 75) + 2 * n - 14\n"
                )
                good_py.write_text(standalone_good, encoding="utf-8")
                ok, matched, total, msg = check_python_answer_equivalence(orig_js, good_py, spec)
                assert ok and matched == total, msg

                float_good = tdir / "a_k3_float_good.py"
                float_good.write_text(
                    standalone_good.replace("return ", "return float(")
                    .replace("- 7\n", "- 7)\n")
                    .replace("+ 19\n", "+ 19)\n")
                    .replace("- 14\n", "- 14)\n"),
                    encoding="utf-8",
                )
                ok_fl, matched_fl, _, msg_fl = check_python_answer_equivalence(orig_js, float_good, spec)
                assert ok_fl and matched_fl == total, msg_fl

                bad_half = tdir / "a_k3_bad_half.py"
                bad_half.write_text(
                    "def solve(x: int) -> float:\n    return 3.0 * int(x) - 6.5\n", encoding="utf-8"
                )
                ok_half, _, _, _ = check_python_answer_equivalence(orig_js, bad_half, spec)
                assert not ok_half

                bad_py = tdir / "a_k3_bad.py"
                bad_py.write_text("def solve(x: int) -> int:\n    return 3 * int(x) - 7\n", encoding="utf-8")
                ok_bad, matched_bad, _, _ = check_python_answer_equivalence(orig_js, bad_py, spec)
                assert not ok_bad and matched_bad < total


def test_family_b_states_have_distinct_one_step_signatures() -> None:
    specs = [s for s in all_program_specs() if s.family == "B"]
    for spec in specs:
        reached_outputs = set()
        for steps in range(spec.k):
            prefix = "a" * steps
            sig = tuple(
                (eval_reference_py(spec, prefix + ev)["state"], eval_reference_py(spec, prefix + ev)["count"])
                for ev in ("a", "b", "c")
            )
            reached_outputs.add(sig)
        assert len(reached_outputs) == spec.k
