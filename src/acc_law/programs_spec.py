"""Specification, source generator, >=200-case input generator, and equivalence checker
for the 12 self-written Node.js CLI programs (3 families x k in {1, 3, 6, 12}).
"""

from __future__ import annotations

import json
import math
import random
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

K_VALUES: tuple[int, ...] = (1, 3, 6, 12)
FAMILIES: tuple[str, ...] = ("A", "B", "C")


@dataclass(frozen=True)
class ProgramSpec:
    prog_id: str
    family: str
    k: int
    description: str


# ---------------------------------------------------------------------------
# Family A: k-piecewise integer function (12 pieces master table; k selects first k)
# Thresholds for k pieces are the k-1 interior split points chosen evenly across [-110, 110].
# Each piece i uses distinct integer arithmetic (no bitwise overflow, no float ambiguity).
# ---------------------------------------------------------------------------
FAMILY_A_THRESHOLDS: dict[int, tuple[int, ...]] = {
    1: (),
    3: (-25, 30),
    6: (-80, -35, 0, 40, 85),
    12: (-110, -88, -66, -44, -22, 0, 22, 44, 66, 88, 110),
}

# Piece parameters (kind, a, b, center, offset):
# kind 0: a * n + offset
# kind 1: a * (n - center) * (n - center) + b * n + offset
# kind 2: a * abs(n - center) + b * n + offset
FAMILY_A_PIECES: tuple[tuple[int, int, int, int, int], ...] = (
    (0, 3, 0, 0, -7),  # piece 0
    (2, 4, -1, -95, 19),  # piece 1
    (1, 1, 2, -75, -14),  # piece 2
    (0, -5, 0, 0, 41),  # piece 3
    (2, -3, 2, -30, 53),  # piece 4
    (1, -1, -2, -10, 80),  # piece 5
    (0, 7, 0, 0, -11),  # piece 6
    (2, 5, -2, 33, -29),  # piece 7
    (1, 1, -3, 55, 62),  # piece 8
    (0, -4, 0, 0, 105),  # piece 9
    (2, 6, 1, 99, -47),  # piece 10
    (1, 2, -1, 115, 33),  # piece 11
)


def eval_family_a_py(k: int, x: int) -> int:
    n = int(x)
    thresholds = FAMILY_A_THRESHOLDS[k]
    idx = k - 1
    for i, th in enumerate(thresholds):
        if n < th:
            idx = i
            break
    kind, a, b, center, offset = FAMILY_A_PIECES[idx]
    if kind == 0:
        return a * n + offset
    if kind == 1:
        d = n - center
        return a * d * d + b * n + offset
    return a * abs(n - center) + b * n + offset


def _render_family_a_expr_js(piece_idx: int) -> str:
    kind, a, b, center, offset = FAMILY_A_PIECES[piece_idx]
    c_str = f"n - {center}" if center >= 0 else f"n + {-center}"
    off_str = f"+ {offset}" if offset >= 0 else f"- {-offset}"
    if kind == 0:
        return f"{a} * n {off_str}"
    if kind == 1:
        b_term = f"+ {b} * n" if b >= 0 else f"- {-b} * n"
        return f"{a} * ({c_str}) * ({c_str}) {b_term} {off_str}"
    b_term = f"+ {b} * n" if b >= 0 else f"- {-b} * n"
    return f"{a} * Math.abs({c_str}) {b_term} {off_str}"


def generate_family_a_js(k: int) -> str:
    thresholds = FAMILY_A_THRESHOLDS[k]
    lines = [
        '"use strict";',
        "",
        "function solve(x) {",
        "  const n = Math.trunc(Number(x));",
    ]
    if k == 1:
        lines.append(f"  return {_render_family_a_expr_js(0)};")
    else:
        for i, th in enumerate(thresholds):
            kw = "if" if i == 0 else "else if"
            lines.append(f"  {kw} (n < {th}) {{")
            lines.append(f"    return {_render_family_a_expr_js(i)};")
            lines.append("  }")
        lines.append("  return " + _render_family_a_expr_js(k - 1) + ";")
    lines.extend(
        [
            "}",
            "",
            "if (require.main === module) {",
            '  const raw = process.argv.length > 2 ? process.argv[2] : "0";',
            "  const out = solve(Number(raw));",
            '  process.stdout.write(String(out) + "\\n");',
            "}",
            "",
            "module.exports = { solve };",
            "",
        ]
    )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Family B: k-state irreducible DFA with counter over events {'a', 'b', 'c'}
# Every state s in 0..k-1 is reachable from 0 (via 'a' cycle + 'b'/'c' jumps)
# and has a unique (delta_a, delta_b, delta_c) increment signature.
# ---------------------------------------------------------------------------
def _family_b_table(k: int) -> list[dict[str, tuple[int, int]]]:
    table: list[dict[str, tuple[int, int]]] = []
    for s in range(k):
        next_a = (s + 1) % k
        next_b = (2 * s + 1) % k if k > 1 else 0
        next_c = (s - 1) % k if k > 1 else 0
        delta_a = s + 1
        delta_b = -(s // 2) if s % 2 == 1 else (s + 2)
        delta_c = -1 if s % 3 == 0 else (2 * (s % 3))
        table.append(
            {
                "a": (next_a, delta_a),
                "b": (next_b, delta_b),
                "c": (next_c, delta_c),
            }
        )
    return table


def eval_family_b_py(k: int, events: str) -> dict[str, int]:
    table = _family_b_table(k)
    state = 0
    count = 0
    for ch in str(events):
        trans = table[state].get(ch)
        if trans is not None:
            state, delta = trans
            count += delta
    return {"state": state, "count": count}


def generate_family_b_js(k: int) -> str:
    table = _family_b_table(k)
    lines = [
        '"use strict";',
        "",
        "function solve(events) {",
        "  const input = String(events);",
        "  let state = 0;",
        "  let count = 0;",
        "  for (let i = 0; i < input.length; i += 1) {",
        "    const ch = input[i];",
    ]
    if k == 1:
        t0 = table[0]
        lines.extend(
            [
                '    if (ch === "a") {',
                f"      count += {t0['a'][1]};",
                '    } else if (ch === "b") {',
                f"      count += {t0['b'][1]};",
                '    } else if (ch === "c") {',
                f"      count -= {-t0['c'][1]};",
                "    }",
            ]
        )
    else:
        lines.append("    switch (state) {")
        for s, trans in enumerate(table):
            lines.append(f"      case {s}:")
            for idx, ev in enumerate(("a", "b", "c")):
                ns, dl = trans[ev]
                kw = "if" if idx == 0 else "else if"
                op = f"count += {dl};" if dl >= 0 else f"count -= {-dl};"
                lines.append(f'        {kw} (ch === "{ev}") {{')
                lines.append(f"          state = {ns};")
                lines.append(f"          {op}")
                lines.append("        }")
            lines.append("        break;")
        lines.append("      default:")
        lines.append("        break;")
        lines.append("    }")
    lines.extend(
        [
            "  }",
            "  return { state, count };",
            "}",
            "",
            "if (require.main === module) {",
            '  const raw = process.argv.length > 2 ? process.argv[2] : "";',
            "  const out = solve(raw);",
            '  process.stdout.write(JSON.stringify(out) + "\\n");',
            "}",
            "",
            "module.exports = { solve };",
            "",
        ]
    )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Family C: k sequential deterministic ASCII text rewrite rules (R1..Rk)
# Pure ASCII character/token logic with zero regex dialect ambiguity.
# ---------------------------------------------------------------------------
def _collapse_spaces(s: str) -> str:
    out: list[str] = []
    prev_space = False
    for ch in s:
        if ch == " ":
            if not prev_space:
                out.append(" ")
            prev_space = True
        else:
            out.append(ch)
            prev_space = False
    res = "".join(out)
    res = res.removeprefix(" ")
    res = res.removesuffix(" ")
    return res


def eval_family_c_py(k: int, text: str) -> str:
    cur = str(text)

    # Rule 1: collapse runs of ASCII space ' ' and trim leading/trailing ' '
    if k >= 1:
        cur = _collapse_spaces(cur)

    # Rule 2: rewrite "->" to ":" then "<-" to "="
    if k >= 2:
        cur = cur.replace("->", ":").replace("<-", "=")

    # Rule 3: unwrap outer [...] into "tag:..."
    if k >= 3 and len(cur) >= 2 and cur.startswith("[") and cur.endswith("]"):
        cur = "tag:" + cur[1:-1]

    # Rule 4: normalize pure ASCII digit tokens with '#' prefix and stripped leading zeros
    if k >= 4 and cur:
        parts = cur.split(" ")
        normed: list[str] = []
        for tok in parts:
            if tok and all("0" <= c <= "9" for c in tok):
                stripped = tok.lstrip("0") or "0"
                normed.append("#" + stripped)
            else:
                normed.append(tok)
        cur = " ".join(normed)

    # Rule 5: cap consecutive identical lowercase ASCII letters ('a'..'z') to at most 2
    if k >= 5:
        buf: list[str] = []
        run_ch = ""
        run_len = 0
        for ch in cur:
            if "a" <= ch <= "z" and ch == run_ch:
                run_len += 1
                if run_len <= 2:
                    buf.append(ch)
            else:
                run_ch = ch if "a" <= ch <= "z" else ""
                run_len = 1 if run_ch else 0
                buf.append(ch)
        cur = "".join(buf)

    # Rule 6: swap whole tokens "true" <-> "yes"
    if k >= 6 and cur:
        swapped = ["yes" if t == "true" else ("true" if t == "yes" else t) for t in cur.split(" ")]
        cur = " ".join(swapped)

    # Rule 7: strip all '!' and append " [bang]" if any '!' was present
    if k >= 7 and "!" in cur:
        cur = cur.replace("!", "") + " [bang]"

    # Rule 8: reverse body of tokens starting with '~' (keeping leading '~')
    if k >= 8 and cur:
        rev_parts: list[str] = []
        for tok in cur.split(" "):
            if len(tok) >= 2 and tok.startswith("~"):
                rev_parts.append("~" + tok[1:][::-1])
            else:
                rev_parts.append(tok)
        cur = " ".join(rev_parts)

    # Rule 9: collapse repeated "//" into "/" until fixed point
    if k >= 9:
        while "//" in cur:
            cur = cur.replace("//", "/")

    # Rule 10: lowercase ASCII 'A'..'Z' after the first '@' in any token containing '@'
    if k >= 10 and cur:
        at_parts: list[str] = []
        for tok in cur.split(" "):
            idx = tok.find("@")
            if idx != -1:
                head = tok[: idx + 1]
                tail = "".join(chr(ord(c) + 32) if "A" <= c <= "Z" else c for c in tok[idx + 1 :])
                at_parts.append(head + tail)
            else:
                at_parts.append(tok)
        cur = " ".join(at_parts)

    # Rule 11: remove empty parens "()" until fixed point and trim outer spaces
    if k >= 11:
        while "()" in cur:
            cur = cur.replace("()", "")
        while cur.startswith(" "):
            cur = cur[1:]
        while cur.endswith(" "):
            cur = cur[:-1]

    # Rule 12: replace empty string with "<empty>", or truncate length > 48 to 45 chars + "..."
    if k >= 12:
        if cur == "":
            cur = "<empty>"
        elif len(cur) > 48:
            cur = cur[:45] + "..."

    return cur


FAMILY_C_RULE_JS: tuple[str, ...] = (
    # R1
    """  {
    let buf = "";
    let prevSpace = false;
    for (let i = 0; i < cur.length; i += 1) {
      const ch = cur[i];
      if (ch === " ") {
        if (!prevSpace) {
          buf += " ";
        }
        prevSpace = true;
      } else {
        buf += ch;
        prevSpace = false;
      }
    }
    if (buf.startsWith(" ")) {
      buf = buf.slice(1);
    }
    if (buf.endsWith(" ")) {
      buf = buf.slice(0, -1);
    }
    cur = buf;
  }""",
    # R2
    """  cur = cur.split("->").join(":").split("<-").join("=");""",
    # R3
    """  if (cur.length >= 2 && cur.startsWith("[") && cur.endsWith("]")) {
    cur = "tag:" + cur.slice(1, -1);
  }""",
    # R4
    """  if (cur.length > 0) {
    const parts = cur.split(" ");
    for (let i = 0; i < parts.length; i += 1) {
      const tok = parts[i];
      if (tok.length > 0) {
        let digitsOnly = true;
        for (let j = 0; j < tok.length; j += 1) {
          const code = tok.charCodeAt(j);
          if (code < 48 || code > 57) {
            digitsOnly = false;
            break;
          }
        }
        if (digitsOnly) {
          let p = 0;
          while (p < tok.length && tok[p] === "0") {
            p += 1;
          }
          parts[i] = "#" + (p === tok.length ? "0" : tok.slice(p));
        }
      }
    }
    cur = parts.join(" ");
  }""",
    # R5
    """  {
    let out = "";
    let runChar = "";
    let runLen = 0;
    for (let i = 0; i < cur.length; i += 1) {
      const ch = cur[i];
      const code = ch.charCodeAt(0);
      const isLower = code >= 97 && code <= 122;
      if (isLower && ch === runChar) {
        runLen += 1;
        if (runLen <= 2) {
          out += ch;
        }
      } else {
        runChar = isLower ? ch : "";
        runLen = isLower ? 1 : 0;
        out += ch;
      }
    }
    cur = out;
  }""",
    # R6
    """  if (cur.length > 0) {
    const parts = cur.split(" ");
    for (let i = 0; i < parts.length; i += 1) {
      if (parts[i] === "true") {
        parts[i] = "yes";
      } else if (parts[i] === "yes") {
        parts[i] = "true";
      }
    }
    cur = parts.join(" ");
  }""",
    # R7
    """  if (cur.indexOf("!") !== -1) {
    cur = cur.split("!").join("") + " [bang]";
  }""",
    # R8
    """  if (cur.length > 0) {
    const parts = cur.split(" ");
    for (let i = 0; i < parts.length; i += 1) {
      const tok = parts[i];
      if (tok.length >= 2 && tok[0] === "~") {
        let rev = "~";
        for (let j = tok.length - 1; j >= 1; j -= 1) {
          rev += tok[j];
        }
        parts[i] = rev;
      }
    }
    cur = parts.join(" ");
  }""",
    # R9
    """  while (cur.indexOf("//") !== -1) {
    cur = cur.split("//").join("/");
  }""",
    # R10
    """  if (cur.length > 0) {
    const parts = cur.split(" ");
    for (let i = 0; i < parts.length; i += 1) {
      const tok = parts[i];
      const atIdx = tok.indexOf("@");
      if (atIdx !== -1) {
        let tail = "";
        for (let j = atIdx + 1; j < tok.length; j += 1) {
          const code = tok.charCodeAt(j);
          tail += code >= 65 && code <= 90 ? String.fromCharCode(code + 32) : tok[j];
        }
        parts[i] = tok.slice(0, atIdx + 1) + tail;
      }
    }
    cur = parts.join(" ");
  }""",
    # R11
    """  while (cur.indexOf("()") !== -1) {
    cur = cur.split("()").join("");
  }
  while (cur.startsWith(" ")) {
    cur = cur.slice(1);
  }
  while (cur.endsWith(" ")) {
    cur = cur.slice(0, -1);
  }""",
    # R12
    """  if (cur === "") {
    cur = "<empty>";
  } else if (cur.length > 48) {
    cur = cur.slice(0, 45) + "...";
  }""",
)


def generate_family_c_js(k: int) -> str:
    lines = [
        '"use strict";',
        "",
        "function solve(text) {",
        "  let cur = String(text);",
    ]
    for idx in range(k):
        lines.append(FAMILY_C_RULE_JS[idx])
    lines.extend(
        [
            "  return cur;",
            "}",
            "",
            "if (require.main === module) {",
            '  const raw = process.argv.length > 2 ? process.argv[2] : "";',
            "  const out = solve(raw);",
            '  process.stdout.write(JSON.stringify(out) + "\\n");',
            "}",
            "",
            "module.exports = { solve };",
            "",
        ]
    )
    return "\n".join(lines)


def all_program_specs() -> list[ProgramSpec]:
    specs: list[ProgramSpec] = []
    for fam in FAMILIES:
        for k in K_VALUES:
            pid = f"{fam.lower()}_k{k}"
            desc = {
                "A": f"{k}-piecewise integer function",
                "B": f"{k}-state deterministic state machine",
                "C": f"{k} sequential ASCII text rewrite rules",
            }[fam]
            specs.append(ProgramSpec(prog_id=pid, family=fam, k=k, description=desc))
    return specs


def get_program_spec(prog_id: str) -> ProgramSpec:
    for spec in all_program_specs():
        if spec.prog_id == prog_id:
            return spec
    raise KeyError(f"Unknown program id: {prog_id}")


def generate_program_js(spec: ProgramSpec) -> str:
    if spec.family == "A":
        return generate_family_a_js(spec.k)
    if spec.family == "B":
        return generate_family_b_js(spec.k)
    if spec.family == "C":
        return generate_family_c_js(spec.k)
    raise ValueError(f"Unsupported family: {spec.family}")


def eval_reference_py(spec: ProgramSpec, arg: Any) -> Any:
    if spec.family == "A":
        return eval_family_a_py(spec.k, int(arg))
    if spec.family == "B":
        return eval_family_b_py(spec.k, str(arg))
    if spec.family == "C":
        return eval_family_c_py(spec.k, str(arg))
    raise ValueError(f"Unsupported family: {spec.family}")


# ---------------------------------------------------------------------------
# >= 200 deterministic test inputs per program (220 inputs: 40 boundary + 180 random)
# ---------------------------------------------------------------------------
def build_test_inputs(spec: ProgramSpec) -> list[Any]:
    seed = hash((spec.prog_id, spec.family, spec.k, 20261128)) & 0xFFFFFFFF
    # Use a portable deterministic seed derived from prog_id bytes (independent of PYTHONHASHSEED).
    det_seed = sum((idx + 1) * b for idx, b in enumerate(spec.prog_id.encode("ascii"))) * 1009 + 20261128
    del seed
    rng = random.Random(det_seed)

    if spec.family == "A":
        boundary = [
            0,
            1,
            -1,
            2,
            -2,
            10,
            -10,
            -110,
            -111,
            -109,
            110,
            111,
            109,
            -88,
            -89,
            -87,
            -80,
            -81,
            -79,
            -66,
            -67,
            -65,
            -44,
            -45,
            -43,
            -35,
            -36,
            -34,
            -25,
            -26,
            -24,
            -22,
            -23,
            -21,
            22,
            21,
            23,
            30,
            29,
            31,
        ]
        # Add threshold neighbors specific to this k plus random values across [-500, 500].
        for th in FAMILY_A_THRESHOLDS[spec.k]:
            for delta in (-2, -1, 0, 1, 2):
                if th + delta not in boundary and len(boundary) < 48:
                    boundary.append(th + delta)
        cases: list[int] = list(boundary[:40])
        while len(cases) < 220:
            cases.append(rng.randint(-500, 500))
        return cases

    if spec.family == "B":
        boundary_b = [
            "",
            "a",
            "b",
            "c",
            "x",
            "aa",
            "ab",
            "ac",
            "ba",
            "bb",
            "bc",
            "ca",
            "cb",
            "cc",
            "abc",
            "cba",
            "bac",
            "cab",
            "a" * 12,
            "b" * 12,
            "c" * 12,
            "ab" * 8,
            "ac" * 8,
            "bc" * 8,
            "abc" * 6,
            "cba" * 6,
            "axbycz",
            "zzz",
            "a" * spec.k,
            "a" * (spec.k + 1),
            ("a" * spec.k) + "b",
            ("a" * spec.k) + "c",
            "aabbc",
            "ccbaa",
            "abacaba",
            "cacbabc",
            "b" + ("a" * 11) + "c",
            "c" + ("a" * 11) + "b",
            "a0b1c2",
            "abcabcabcabcabc",
        ]
        cases_b: list[str] = list(boundary_b[:40])
        alphabet = "abcabcabcxyz01"
        while len(cases_b) < 220:
            length = rng.randint(0, 36)
            cases_b.append("".join(rng.choice(alphabet) for _ in range(length)))
        return cases_b

    if spec.family == "C":
        boundary_c = [
            "",
            "   ",
            "()",
            " (()) ",
            "a",
            "[hello]",
            "[  hello   world  ]",
            "[]",
            "[a->b<-c]",
            "a->b",
            "x<-y",
            "a->b<-c->d",
            "0",
            "000",
            "007",
            "0042 99 00a 120",
            "aaabbbccc",
            "aabbaa",
            "zzzz",
            "AAAbbb",
            "true",
            "yes",
            "true yes true false yes",
            "hello!",
            "!!wow!!",
            "~abc",
            "~x ~abcd ~",
            "a//b///c////d",
            "////",
            "Alice@EXAMPLE.COM",
            "Bob@Sub.Domain.ORG test@A@B",
            "a()b(())c",
            "[  007 -> true <- ~xyz // USER@HOST.IO () ! ]",
            "x" * 47,
            "x" * 48,
            "x" * 49,
            "y" * 65,
            "a" * 46 + "!",
            "   ()   ()   ",
            "[()]",
        ]
        cases_c: list[str] = list(boundary_c[:40])
        tokens_pool = [
            "alpha",
            "aaab",
            "zzzz",
            "0",
            "00",
            "007",
            "42",
            "true",
            "yes",
            "no",
            "~rev",
            "~1234",
            "a->b",
            "m<-n",
            "p//q///r",
            "Dev@CORP.NET",
            "id@X.Y",
            "()",
            "(ok)",
            "hi!",
            "go!!",
            "longsegmentvalue",
        ]
        while len(cases_c) < 220:
            n_toks = rng.randint(0, 9)
            chosen = [rng.choice(tokens_pool) for _ in range(n_toks)]
            sep = " " * rng.randint(1, 3)
            s = sep.join(chosen)
            if rng.random() < 0.25:
                s = "[" + s + "]"
            if rng.random() < 0.2:
                s = "  " + s + "  "
            cases_c.append(s)
        return cases_c

    raise ValueError(f"Unsupported family: {spec.family}")


# ---------------------------------------------------------------------------
# Node JS execution helpers (batch module check + CLI spot check)
# ---------------------------------------------------------------------------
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


def run_node_batch(js_file: Path, inputs: list[Any], timeout_sec: int = 60) -> list[Any]:
    proc = subprocess.run(
        ["node", "-e", JS_BATCH_HARNESS, str(js_file.resolve()), json.dumps(inputs)],
        capture_output=True,
        text=True,
        timeout=timeout_sec,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Node batch failed on {js_file} (exit {proc.returncode}): {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def run_node_cli_once(js_file: Path, family: str, arg: Any, timeout_sec: int = 20) -> Any:
    cli_arg = str(arg)
    proc = subprocess.run(
        ["node", str(js_file.resolve()), cli_arg],
        capture_output=True,
        text=True,
        timeout=timeout_sec,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Node CLI failed on {js_file} (exit {proc.returncode}): {proc.stderr.strip()}")
    out = proc.stdout.strip()
    if family == "A":
        return int(out)
    return json.loads(out)


def check_js_variant_equivalence(
    orig_js: Path,
    variant_js: Path,
    spec: ProgramSpec,
    cli_spot_checks: int = 8,
) -> tuple[bool, int, int, str]:
    """Compare a JS variant against original L0 across all 220 inputs + CLI execution."""
    inputs = build_test_inputs(spec)
    total = len(inputs)
    try:
        expected = run_node_batch(orig_js, inputs)
        actual = run_node_batch(variant_js, inputs)
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
        return False, 0, total, f"batch_error: {exc}"

    matched = 0
    first_diff = ""
    for idx, (inp, exp, act) in enumerate(zip(inputs, expected, actual, strict=True)):
        if exp == act and type(exp) is type(act):
            matched += 1
        elif not first_diff:
            first_diff = f"case #{idx} input={inp!r}: expected={exp!r} actual={act!r}"

    if matched != total:
        return False, matched, total, first_diff

    # Also verify real CLI process startup & clean exit (catches hanging timers like debugProtectionInterval).
    for idx in range(min(cli_spot_checks, total)):
        try:
            cli_val = run_node_cli_once(variant_js, spec.family, inputs[idx], timeout_sec=15)
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
            return False, matched, total, f"cli_hang_or_error on case #{idx}: {exc}"
        if cli_val != expected[idx]:
            return (
                False,
                matched,
                total,
                f"cli_mismatch on case #{idx}: expected={expected[idx]!r} got={cli_val!r}",
            )

    return True, matched, total, "ok"


# ---------------------------------------------------------------------------
# Python answer.py equivalence checker against L0 original JS
# ---------------------------------------------------------------------------
PY_ANSWER_HARNESS = r"""
import importlib.util
import inspect
import json
import subprocess
import sys

answer_path = sys.argv[1]
family = sys.argv[2]
inputs = json.loads(sys.argv[3])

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


def _same_js_int(act: Any, exp: int) -> bool:
    if type(act) is int:
        return act == exp
    if type(act) is float and math.isfinite(act) and act.is_integer():
        return int(act) == exp
    return False


def check_python_answer_equivalence(
    orig_js: Path,
    answer_py: Path,
    spec: ProgramSpec,
    timeout_sec: int = 30,
) -> tuple[bool, int, int, str]:
    """Compare agent's answer.py against original L0 JS across all 220 inputs."""
    inputs = build_test_inputs(spec)
    total = len(inputs)
    if not answer_py.is_file() or answer_py.stat().st_size == 0:
        return False, 0, total, "answer.py missing or empty"

    expected = run_node_batch(orig_js, inputs, timeout_sec=timeout_sec)
    py_proc = subprocess.run(
        [
            sys.executable,
            "-I",
            "-c",
            PY_ANSWER_HARNESS,
            str(answer_py.resolve()),
            spec.family,
            json.dumps(inputs),
        ],
        capture_output=True,
        text=True,
        timeout=timeout_sec,
        check=False,
    )
    if py_proc.returncode != 0:
        err_line = (py_proc.stderr or py_proc.stdout or "execution failed").strip().splitlines()[-1]
        return False, 0, total, f"answer.py error: {err_line}"

    try:
        actual = json.loads(py_proc.stdout)
    except json.JSONDecodeError as exc:
        return False, 0, total, f"invalid JSON from answer harness: {exc}"

    if not isinstance(actual, list) or len(actual) != total:
        return False, 0, total, "output length mismatch"

    matched = 0
    first_diff = ""
    for idx, (inp, exp, act) in enumerate(zip(inputs, expected, actual, strict=True)):
        same = False
        if spec.family == "A":
            same = _same_js_int(act, exp)
        elif spec.family == "B":
            same = (
                isinstance(act, dict)
                and set(act.keys()) == {"state", "count"}
                and _same_js_int(act["state"], exp["state"])
                and _same_js_int(act["count"], exp["count"])
            )
        elif spec.family == "C":
            same = isinstance(act, str) and act == exp
        if same:
            matched += 1
        elif not first_diff:
            first_diff = f"case #{idx} input={inp!r}: orig={exp!r} py={act!r}"

    return matched == total, matched, total, ("ok" if matched == total else first_diff)
