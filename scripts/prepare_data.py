"""Download BIRD Mini-Dev (2026-10 release, SQLite) and check that all 500 gold queries run.

    uv run --locked python scripts/prepare_data.py

The runner does the download by itself when the data is missing; this script adds the gold-query check.
"""
from __future__ import annotations

from t2s.config import data_dir, load_env
from t2s.prepare import ensure_data, verify_gold


def main() -> int:
    load_env()
    root = data_dir()
    ensure_data(root)
    failures = verify_gold(root)
    print(f"Data is in {root}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
