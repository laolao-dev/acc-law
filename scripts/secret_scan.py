"""Repository-wide cross-chunk secret scanner."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from acc_law.redact import scan_repo_for_secrets


def main() -> int:
    hits = scan_repo_for_secrets(ROOT)
    print(f"Secret scan across {ROOT}: {len(hits)} hit(s)")
    if hits:
        print(json.dumps(hits, indent=2))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
