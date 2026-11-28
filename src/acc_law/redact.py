"""Chunk-aware secret redaction (pre-disk stdout/stderr filter) and secret scanner."""

from __future__ import annotations

import re
from pathlib import Path

REDACTED_TOKEN = "[REDACTED]"

# Patterns cover Bearer headers, key/token assignments, provider API keys, JWTs, and PEM headers.
SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "bearer_token",
        re.compile(r"(?i)\bBearer\s+(?!\[REDACTED\])[A-Za-z0-9._~+/=-]{10,}"),
    ),
    (
        "named_credential",
        re.compile(
            r"""(?i)\b(?:api[_-]?key|apikey|access[_-]?token|auth[_-]?token|refresh[_-]?token|client[_-]?secret|secret[_-]?key|openai[_-]?api[_-]?key)\b\s*(?:=|:)\s*["']?(?!\[REDACTED\])[A-Za-z0-9._~+/=-]{12,}"""
        ),
    ),
    (
        "openai_or_anthropic_key",
        re.compile(r"\bsk-(?:proj-|live-|test-|ant-)?[A-Za-z0-9_-]{16,}\b"),
    ),
    (
        "github_token",
        re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{22,})\b"),
    ),
    (
        "slack_token",
        re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{16,}\b"),
    ),
    (
        "google_api_key",
        re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
    ),
    (
        "jwt_token",
        re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"),
    ),
    (
        "private_key_pem",
        re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    ),
)


def redact_text(text: str) -> str:
    """Redact all matched credential patterns from a string."""
    out = text
    for name, pattern in SECRET_PATTERNS:
        if name == "bearer_token":
            out = pattern.sub("Bearer " + REDACTED_TOKEN, out)
        elif name == "named_credential":
            out = pattern.sub(lambda m: m.group(0).split("=")[0].split(":")[0] + "=" + REDACTED_TOKEN, out)
        else:
            out = pattern.sub(REDACTED_TOKEN, out)
    return out


class StreamingRedactor:
    """Stateful chunk-aware UTF-8 redactor that scrubs secrets before bytes touch disk.

    Maintains a sliding tail overlap so credentials split across arbitrary OS pipe read()
    boundaries are still matched and redacted prior to flushing.
    """

    def __init__(self, overlap_chars: int = 512) -> None:
        if overlap_chars < 64:
            raise ValueError("overlap_chars must be >= 64")
        self.overlap_chars = overlap_chars
        self._pending_bytes = b""
        self._buffer = ""

    def feed(self, chunk: bytes) -> bytes:
        if not chunk:
            return b""
        raw = self._pending_bytes + chunk
        # Decode complete UTF-8 sequences; hold incomplete trailing multibyte sequence (<=3 bytes).
        decoded, self._pending_bytes = _decode_partial_utf8(raw)
        self._buffer += decoded

        # Scrub the entire current buffer first so a match starting near the front is redacted now.
        self._buffer = redact_text(self._buffer)

        if len(self._buffer) <= self.overlap_chars:
            return b""

        # Prefer splitting at a newline before the overlap window when available; otherwise split cleanly
        # at a whitespace boundary or exact overlap cutoff.
        cutoff = len(self._buffer) - self.overlap_chars
        nl_pos = self._buffer.rfind("\n", 0, cutoff + 1)
        split_at = nl_pos + 1 if nl_pos != -1 else cutoff
        emit_text = self._buffer[:split_at]
        self._buffer = self._buffer[split_at:]
        return redact_text(emit_text).encode("utf-8")

    def finish(self) -> bytes:
        tail = self._pending_bytes.decode("utf-8", errors="replace")
        self._pending_bytes = b""
        final_text = redact_text(self._buffer + tail)
        self._buffer = ""
        return final_text.encode("utf-8")


def _decode_partial_utf8(data: bytes) -> tuple[str, bytes]:
    for trim in range(min(4, len(data)) + 1):
        prefix = data if trim == 0 else data[:-trim]
        try:
            return prefix.decode("utf-8"), (b"" if trim == 0 else data[-trim:])
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace"), b""


SKIP_DIRS = {
    ".git",
    ".venv",
    ".pytest_cache",
    ".ruff_cache",
    "__pycache__",
    "node_modules",
    "docker-work",
    "variants",
}

BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".pdf", ".woff", ".woff2", ".exe", ".dll"}


def scan_text_for_secrets(text: str) -> list[tuple[str, int, str]]:
    """Return list of (pattern_name, offset, redacted_preview) hits in text."""
    hits: list[tuple[str, int, str]] = []
    for name, pattern in SECRET_PATTERNS:
        for match in pattern.finditer(text):
            snippet = match.group(0)
            preview = snippet[:6] + "..." + f"(len={len(snippet)})"
            hits.append((name, match.start(), preview))
    return hits


def scan_file_cross_chunk(path: Path, chunk_size: int = 4096, overlap: int = 512) -> list[dict]:
    """Scan a file across sliding overlapping chunks so cross-chunk secrets cannot hide."""
    findings: list[dict] = []
    seen_offsets: set[tuple[str, int]] = set()
    try:
        raw = path.read_bytes()
    except OSError as exc:
        return [{"file": str(path), "rule": "read_error", "offset": 0, "preview": str(exc)}]

    text = raw.decode("utf-8", errors="ignore")
    step = max(1, chunk_size - overlap)
    pos = 0
    while pos < len(text) or (pos == 0 and text == ""):
        window = text[pos : pos + chunk_size]
        for rule, rel_off, preview in scan_text_for_secrets(window):
            abs_off = pos + rel_off
            key = (rule, abs_off)
            if key not in seen_offsets:
                seen_offsets.add(key)
                findings.append(
                    {
                        "file": str(path),
                        "rule": rule,
                        "offset": abs_off,
                        "preview": preview,
                    }
                )
        if pos + chunk_size >= len(text):
            break
        pos += step
    return findings


def scan_repo_for_secrets(root: Path) -> list[dict]:
    """Recursively scan repository files (excluding skipped tool caches and binary images)."""
    all_hits: list[dict] = []
    root = root.resolve()
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(root).parts
        if any(part in SKIP_DIRS for part in rel_parts):
            continue
        if path.suffix.lower() in BINARY_SUFFIXES:
            continue
        all_hits.extend(scan_file_cross_chunk(path))
    return all_hits
