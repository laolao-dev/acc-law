from __future__ import annotations

import tempfile
from pathlib import Path

from acc_law.redact import REDACTED_TOKEN, StreamingRedactor, redact_text, scan_file_cross_chunk


def _build_fake_bearer() -> str:
    return "Bearer " + "tok_" + ("A9b8C7d6E5f4G3h2" * 2)


def _build_fake_sk() -> str:
    return "sk-" + "proj-" + ("Z1x2C3v4B5n6M7q8W9e0R1t2")


def test_redact_text_covers_bearer_api_key_and_provider_patterns() -> None:
    fake_bearer = _build_fake_bearer()
    fake_sk = _build_fake_sk()
    fake_gh = "ghp_" + ("K9m8N7b6V5c4X3z2L1q0W9e8R7")
    raw = f"Authorization: {fake_bearer}\napiKey = '{fake_sk}'\ngh={fake_gh}\n"
    cleaned = redact_text(raw)
    assert fake_sk not in cleaned
    assert fake_gh not in cleaned
    assert "tok_A9b8" not in cleaned
    assert REDACTED_TOKEN in cleaned


def test_streaming_redactor_catches_secret_split_across_tiny_chunks() -> None:
    fake_sk = _build_fake_sk()
    fake_bearer = _build_fake_bearer()
    payload = (
        '{"type":"item.completed","text":"header ' + fake_bearer + " and key " + fake_sk + ' end"}\n'
    ).encode("utf-8")

    # Feed 7 bytes at a time so every token is sliced across multiple chunk boundaries.
    redactor = StreamingRedactor(overlap_chars=128)
    emitted = bytearray()
    for i in range(0, len(payload), 7):
        emitted.extend(redactor.feed(payload[i : i + 7]))
    emitted.extend(redactor.finish())

    text_out = emitted.decode("utf-8")
    assert fake_sk not in text_out
    assert "tok_A9b8" not in text_out
    assert text_out.count(REDACTED_TOKEN) == 2


def test_cross_chunk_file_scanner_detects_boundary_spanning_secret() -> None:
    fake_sk = _build_fake_sk()
    padding = "x" * 4090
    content = padding + " " + fake_sk + " trailing\n"
    with tempfile.TemporaryDirectory() as tmp:
        fpath = Path(tmp) / "sample.log"
        fpath.write_text(content, encoding="utf-8")
        hits = scan_file_cross_chunk(fpath, chunk_size=4096, overlap=512)
        assert len(hits) == 1
        assert hits[0]["rule"] == "openai_or_anthropic_key"
        fpath.write_text(redact_text(content), encoding="utf-8")
        assert scan_file_cross_chunk(fpath, chunk_size=4096, overlap=512) == []
