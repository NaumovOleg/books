"""Minimal .env loader: KEY=VALUE per line, '#' comments and blank lines
skipped, no quoting/escaping support. Variables already set in the real
environment always win, so `FOO=x python kdp.py ...` still overrides .env."""
from __future__ import annotations

import os
from pathlib import Path


def load_dotenv(path: Path | str = ".env") -> None:
    path = Path(path)
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip())
