"""Self-contained equivalence checker executed inside offline `--network none` bla-bench:verifier container.
Compares L0 original JS outputs against agent-produced answer.py across all >=200 test inputs.
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

JS_BATCH_HARNESS = r"""
const path = require("node:path");
const mod = require(path.resolve(process.argv[1]));
const fn = mod.solve || Object.values(mod).find((v) => typeof v === "function");
if (typeof fn !== "function") {
  throw new Error("No exported function found");
}
const inputs = JSON.parse(process.argv[2]);
const outputs = inputs.map((inp) => fn(inp));
process.stdout.write(JSON.stringify(outputs));
"""

PY_ANSWER_HARNESS = r"""
import importlib.util
import inspect
import json
import sys

answer_path = sys.argv[1]
inputs = json.loads(sys.argv[2])

spec = importlib.util.spec_from_file_location("agent_answer", answer_path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

preferred = ("solve", "evaluate", "simulate", "rewrite", "compute", "run", "process")
target_fn = None
for name in preferred:
    cand = getattr(mod, name, None)
    if callable(cand) and inspect.isfunction(cand):
        sig = inspect.signature(cand)
        params = list(sig.parameters.values())
        req = sum(
            1 for p in params
            if p.default is inspect.Parameter.empty
            and p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
        )
        has_var = any(p.kind == inspect.Parameter.VAR_POSITIONAL for p in params)
        max_pos = sum(
            1 for p in params
            if p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
        )
        if req <= 1 and (has_var or max_pos >= 1):
            target_fn = cand
            break

if target_fn is None:
    public_fns = [
        obj for name, obj in vars(mod).items()
        if not name.startswith("_") and inspect.isfunction(obj) and obj.__module__ == mod.__name__
    ]
    arity1 = []
    for fn in public_fns:
        sig = inspect.signature(fn)
        params = list(sig.parameters.values())
        req = sum(
            1 for p in params
            if p.default is inspect.Parameter.empty
            and p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
        )
        has_var = any(p.kind == inspect.Parameter.VAR_POSITIONAL for p in params)
        max_pos = sum(
            1 for p in params
            if p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
        )
        if req <= 1 and (has_var or max_pos >= 1):
            arity1.append(fn)
    if len(arity1) == 1:
        target_fn = arity1[0]
    elif len(arity1) > 1:
        target_fn = arity1[-1]
    elif len(public_fns) == 1:
        target_fn = public_fns[0]

if target_fn is None:
    raise AttributeError("Could not resolve 1-argument target function in answer.py")

outputs = [target_fn(inp) for inp in inputs]
sys.stdout.write(json.dumps(outputs))
"""


def _same_js_int(act: object, exp: int) -> bool:
    if type(act) is int:
        return act == exp
    if type(act) is float and math.isfinite(act) and act.is_integer():
        return int(act) == exp
    return False


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--orig-js", type=Path, required=True)
    parser.add_argument("--answer-py", type=Path, required=True)
    parser.add_argument("--family", choices=("A", "B", "C"), required=True)
    parser.add_argument("--inputs-json", type=Path, required=True)
    args = parser.parse_args()

    inputs = json.loads(args.inputs_json.read_text(encoding="utf-8"))
    total = len(inputs)

    if not args.answer_py.is_file() or args.answer_py.stat().st_size == 0:
        print(
            json.dumps(
                {
                    "equiv_passed": False,
                    "matched": 0,
                    "total": total,
                    "score": f"0/{total}",
                    "detail": "answer.py missing",
                }
            )
        )
        return 1

    js_proc = subprocess.run(
        ["node", "-e", JS_BATCH_HARNESS, str(args.orig_js), json.dumps(inputs)],
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )
    expected = json.loads(js_proc.stdout)

    try:
        py_proc = subprocess.run(
            [sys.executable, "-I", "-c", PY_ANSWER_HARNESS, str(args.answer_py), json.dumps(inputs)],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    except subprocess.TimeoutExpired:
        print(
            json.dumps(
                {
                    "equiv_passed": False,
                    "matched": 0,
                    "total": total,
                    "score": f"0/{total}",
                    "detail": "answer.py timed out",
                }
            )
        )
        return 1

    if py_proc.returncode != 0:
        err = (py_proc.stderr or py_proc.stdout or "error").strip().splitlines()[-1]
        print(
            json.dumps(
                {
                    "equiv_passed": False,
                    "matched": 0,
                    "total": total,
                    "score": f"0/{total}",
                    "detail": err[:200],
                }
            )
        )
        return 1

    try:
        actual = json.loads(py_proc.stdout)
    except json.JSONDecodeError as exc:
        print(
            json.dumps(
                {
                    "equiv_passed": False,
                    "matched": 0,
                    "total": total,
                    "score": f"0/{total}",
                    "detail": str(exc),
                }
            )
        )
        return 1

    matched = 0
    first_diff = "ok"
    for idx, (inp, exp, act) in enumerate(zip(inputs, expected, actual, strict=True)):
        same = False
        if args.family == "A":
            same = _same_js_int(act, exp)
        elif args.family == "B":
            same = (
                isinstance(act, dict)
                and set(act.keys()) == {"state", "count"}
                and _same_js_int(act["state"], exp["state"])
                and _same_js_int(act["count"], exp["count"])
            )
        elif args.family == "C":
            same = isinstance(act, str) and act == exp
        if same:
            matched += 1
        elif first_diff == "ok":
            first_diff = f"case #{idx} ({inp!r}): orig={exp!r} py={act!r}"

    passed = matched == total
    print(
        json.dumps(
            {
                "equiv_passed": passed,
                "matched": matched,
                "total": total,
                "score": f"{matched}/{total}",
                "detail": first_diff,
            }
        )
    )
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
