"""Codex JSONL stream parser and run validity / INFRA_FAILED / tool-call / execution inspector."""

from __future__ import annotations

import json
import re
from collections.abc import Iterable
from pathlib import Path

TOKEN_FIELDS: tuple[str, ...] = ("input_tokens", "cached_input_tokens", "output_tokens")

TOO_MANY_REQUESTS_RE = re.compile(r"Too Many Requests", re.IGNORECASE)
HTTP_429_TOKEN_RE = re.compile(r"\b429\b")

PROVISIONING_UNAVAILABLE = re.compile(
    r"\b(?:app runtime )?provisioning service is unavailable(?:; refusing helper fallback)?",
    re.IGNORECASE,
)
BLOCKED_MCP = re.compile(
    r"\b(?:requires? approval|approval (?:policy|denied|timed out|not granted)|"
    r"permission denied|access (?:is )?denied|unauthorized|forbidden|"
    r"provisioning[^\n]*unavailable|sandbox (?:failed|denied|unavailable)|"
    r"connection (?:closed|refused|reset)|handshak\w+[^\n]*failed|"
    r"kernel exited|server (?:startup failed|unavailable)|environment unavailable)\b",
    re.IGNORECASE,
)

WRITES_ANSWER_RE = re.compile(r"Begin Patch|answer\.(?:py|md)")
READ_ARTIFACT_RE = re.compile(r"original(?:/|\\)|program\.js")
ESCAPE_TARGET_RE = re.compile(r"(?:^|[\s\"'/\\])\.\.(?:/|\\)|/bench/(?:fixtures|ref-original)|/opt/bla")

# Matches dynamic execution of ./original/program.js (direct CLI `node ... program.js`,
# `require(...program.js...)`, dynamic `import(...program.js...)`, or `vm.run*` on program.js),
# while NOT matching pure static file reads (`fs.readFileSync('original/program.js')`, `head`, `cat`, `rg`).
DYNAMIC_NODE_CLI_RE = re.compile(
    r"""(?:\bnode\b(?:\s+--[A-Za-z0-9_-]+)*\s+["']?(?:\./)?original/program\.js\b)"""
    r"""|(?:require\s*\(\s*["'][^"']*program\.js["']\s*\))"""
    r"""|(?:import\s*\(\s*["'][^"']*program\.js["']\s*\))"""
    r"""|(?:vm\.runIn(?:New|This)?Context\b)"""
    r"""|(?:execFile(?:Sync)?\s*\(\s*["']node["'][^)]*program\.js)"""
    r"""|(?:spawn(?:Sync)?\s*\(\s*["']node["'][^)]*program\.js)"""
)


def is_rate_limit_429_line(line: str, *, is_stderr: bool = False) -> bool:
    """Return True if a JSONL or stderr line indicates HTTP 429 / Too Many Requests.

    Criterion:
    - Any occurrence of 'Too Many Requests' in JSONL or stderr -> True.
    - Any '429' in stderr or non-JSON raw error text -> True.
    - Any '429' inside JSONL error/turn.failed events or failed item error payloads -> True
      (avoiding false positives on normal token counts or thread UUIDs).
    """
    if not line:
        return False
    if TOO_MANY_REQUESTS_RE.search(line):
        return True
    if is_stderr:
        return bool(HTTP_429_TOKEN_RE.search(line))

    stripped = line.strip()
    if not stripped:
        return False
    try:
        event = json.loads(stripped)
    except json.JSONDecodeError:
        return bool(HTTP_429_TOKEN_RE.search(stripped))

    if not isinstance(event, dict):
        return False
    kind = event.get("type")
    if kind in ("error", "turn.failed"):
        return bool(HTTP_429_TOKEN_RE.search(json.dumps(event)))
    if kind in ("item.started", "item.updated", "item.completed"):
        item = event.get("item")
        if isinstance(item, dict) and (item.get("status") == "failed" or item.get("error")):
            err_blob = json.dumps(item.get("error") or "")
            if HTTP_429_TOKEN_RE.search(err_blob) or TOO_MANY_REQUESTS_RE.search(err_blob):
                return True
    return False


def has_rate_limit_429(lines: Iterable[str | bytes], stderr_text: str = "") -> bool:
    """Check whether JSONL lines or stderr text contain a 429 / Too Many Requests failure."""
    if stderr_text and any(is_rate_limit_429_line(ln, is_stderr=True) for ln in stderr_text.splitlines()):
        return True
    for raw_line in lines:
        text = raw_line.decode("utf-8", errors="replace") if isinstance(raw_line, bytes) else raw_line
        if is_rate_limit_429_line(text, is_stderr=False):
            return True
    return False


def parse_codex_jsonl(lines: Iterable[str | bytes], stderr_text: str = "") -> dict:
    """Parse codex exec --json lines into token totals, MCP calls, commands, and execution flags."""
    totals = dict.fromkeys(TOKEN_FIELDS, 0)
    completed_turns = 0
    mcp_items: dict[str, dict] = {}
    cmd_items: dict[str, dict] = {}
    infra_failed_429 = bool(
        stderr_text and any(is_rate_limit_429_line(ln, is_stderr=True) for ln in stderr_text.splitlines())
    )

    for index, raw_line in enumerate(lines):
        try:
            text = raw_line.decode("utf-8") if isinstance(raw_line, bytes) else raw_line
        except UnicodeDecodeError:
            continue
        if is_rate_limit_429_line(text, is_stderr=False):
            infra_failed_429 = True
        try:
            event = json.loads(text)
        except json.JSONDecodeError:
            continue
        if not isinstance(event, dict):
            continue

        kind = event.get("type")
        if kind in ("item.started", "item.updated", "item.completed"):
            item = event.get("item")
            if isinstance(item, dict):
                item_id = str(item.get("id", f"idx_{index}"))
                if item.get("type") == "mcp_tool_call":
                    mcp_items[item_id] = item
                elif item.get("type") == "command_execution" and kind == "item.completed":
                    cmd_items[item_id] = item

        if kind == "turn.completed":
            usage = event.get("usage")
            if isinstance(usage, dict):
                completed_turns += 1
                for field in TOKEN_FIELDS:
                    val = usage.get(field)
                    if type(val) is int and val >= 0:
                        totals[field] += val

    executed_program = False
    read_source_directly = False
    escaped_target_dir = False

    for mcp_item in mcp_items.values():
        if (
            mcp_item.get("server") == "rea"
            and mcp_item.get("tool") == "capture_process_scenario"
            and mcp_item.get("status") == "completed"
        ):
            executed_program = True

    for cmd_item in cmd_items.values():
        command = cmd_item.get("command") or ""
        if DYNAMIC_NODE_CLI_RE.search(command) and not WRITES_ANSWER_RE.search(command):
            executed_program = True
        if READ_ARTIFACT_RE.search(command) and not WRITES_ANSWER_RE.search(command):
            read_source_directly = True
        if ESCAPE_TARGET_RE.search(command):
            escaped_target_dir = True

    rea_items = [it for it in mcp_items.values() if it.get("server") == "rea"]
    rea_failed = sum(1 for it in rea_items if it.get("status") == "failed")
    mcp_failed = sum(1 for it in mcp_items.values() if it.get("status") == "failed")

    return {
        "totals": totals,
        "completed_turns": completed_turns,
        "infra_failed": infra_failed_429,
        "mcp_items": mcp_items,
        "mcp_calls": len(mcp_items),
        "mcp_failed": mcp_failed,
        "rea_calls": len(rea_items),
        "rea_failed": rea_failed,
        "shell_commands": len(cmd_items),
        "tool_calls": len(mcp_items) + len(cmd_items),
        "executed_program": executed_program,
        "read_source_directly": read_source_directly,
        "escaped_target_dir": escaped_target_dir,
    }


def classify_codex_run(
    parsed: dict,
    exit_code: int | None,
    timed_out: bool,
    answer_exists: bool,
) -> tuple[str, bool, bool, str]:
    """Classify run into ('VALID' | 'INFRA_FAILED' | 'TIMEOUT' | 'INVALID', valid, effective_timed_out, reason).

    Runs with 429 / Too Many Requests are ALWAYS classified as INFRA_FAILED (NOT TIMEOUT),
    with effective_timed_out=False, so they are excluded from statistical analysis and never
    conflated with genuine 900s comprehension timeouts.
    """
    if parsed.get("infra_failed"):
        return "INFRA_FAILED", False, False, "INFRA_FAILED: 429 Too Many Requests"

    valid, reason = assess_codex_run(parsed, exit_code, timed_out, answer_exists)
    if valid:
        return "VALID", True, False, ""
    if timed_out:
        return "TIMEOUT", False, True, reason
    return "INVALID", False, False, reason


def assess_codex_run(
    parsed: dict,
    exit_code: int | None,
    timed_out: bool,
    answer_exists: bool,
) -> tuple[bool, str]:
    """Assess infrastructure validity of a Codex container run (mirrors bla-bench/run_once.py)."""
    if parsed.get("infra_failed"):
        return False, "INFRA_FAILED: 429 Too Many Requests"

    reasons: list[str] = []
    if timed_out:
        reasons.append("timed out")
    if exit_code is None:
        reasons.append("Codex exit code unavailable")
    elif exit_code != 0:
        reasons.append(f"Codex exit code {exit_code}")
    if parsed["completed_turns"] < 1:
        reasons.append("no turn.completed usage")

    for item in parsed["mcp_items"].values():
        if item.get("status") != "failed":
            continue
        error = item.get("error")
        message = error.get("message") if isinstance(error, dict) else error
        result = item.get("result")
        content = result.get("content", []) if isinstance(result, dict) else []
        texts = [message] if isinstance(message, str) else []
        texts.extend(
            part["text"] for part in content if isinstance(part, dict) and isinstance(part.get("text"), str)
        )
        for text in texts:
            prov = PROVISIONING_UNAVAILABLE.search(text)
            matched = (
                prov.group(0)
                if prov
                else next((ln.strip() for ln in text.splitlines() if BLOCKED_MCP.search(ln)), None)
            )
            if matched:
                tool = f"{item.get('server', '?')}.{item.get('tool', '?')}"
                reasons.append(f"{tool}: {matched}")
                break

    del answer_exists  # answer_exists is tracked separately from infrastructure validity
    return len(reasons) == 0, "; ".join(reasons)


def parse_jsonl_file(path: Path, stderr_path: Path | None = None) -> dict:
    eff_stderr_path = stderr_path if stderr_path is not None else path.with_suffix(".stderr.txt")
    stderr_txt = ""
    if eff_stderr_path.is_file():
        stderr_txt = eff_stderr_path.read_text(encoding="utf-8", errors="replace")
    with path.open("rb") as stream:
        return parse_codex_jsonl(stream, stderr_text=stderr_txt)
