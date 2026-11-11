"""Download BIRD Mini-Dev (2026-10 release, SQLite) into T2S_DATA_DIR and check it.

    uv run --locked --extra data python scripts/prepare_data.py

Fetches the questions and official fixed prompts from Hugging Face (birdsql/bird_mini_dev) and the SQLite
databases from the "BIRD Dev Complete Package" on Google Drive that the dataset card links to, then runs
all 500 gold queries once to confirm they execute and return rows.
"""
from __future__ import annotations

import json
import os
import sqlite3
import sys
import urllib.request
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from t2s.config import data_dir, load_env  # noqa: E402
from t2s.data import DB_SUBDIR, PROMPTS_FILE, QUESTIONS_FILE  # noqa: E402

HF = "https://huggingface.co/datasets/birdsql/bird_mini_dev/resolve/main/"
FILES = {QUESTIONS_FILE: "data/mini_dev_sqlite.jsonl", PROMPTS_FILE: "baseline_inference/mini_dev_sqlite.jsonl"}
DRIVE_ID = "13VLWIwpw5E3d5DUkMvzw7hvHE67a4XkG"
ZIP_NAME = "bird_dev_complete_package.zip"
PREFIX = "minidev/MINIDEV/dev_databases/"


def main() -> int:
    load_env()
    root = data_dir()
    root.mkdir(parents=True, exist_ok=True)
    for name, remote in FILES.items():
        if not (root / name).exists():
            print("downloading", remote)
            urllib.request.urlretrieve(HF + remote, root / name)
    if not (root / DB_SUBDIR).exists():
        archive = root / ZIP_NAME
        if not archive.exists():
            import gdown

            gdown.download(id=DRIVE_ID, output=str(archive), quiet=False)
        with zipfile.ZipFile(archive) as z:
            for info in z.infolist():
                if not info.filename.startswith(PREFIX) or info.filename.endswith(".DS_Store") or info.is_dir():
                    continue
                target = (root / info.filename).resolve()
                if root.resolve() not in target.parents:
                    raise SystemExit(f"unsafe path in archive: {info.filename}")
                target.parent.mkdir(parents=True, exist_ok=True)
                with z.open(info) as src, target.open("wb") as dst:
                    while chunk := src.read(1 << 20):
                        dst.write(chunk)
    rows = [json.loads(line) for line in (root / QUESTIONS_FILE).open(encoding="utf-8")]
    failures = 0
    for r in rows:
        db = root / DB_SUBDIR / r["db_id"] / f"{r['db_id']}.sqlite"
        con = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
        try:
            if not con.execute(r["SQL"]).fetchall():
                failures += 1
                print("empty gold result:", r["question_id"])
        except sqlite3.Error as e:
            failures += 1
            print("gold SQL failed:", r["question_id"], e)
        finally:
            con.close()
    print(f"{len(rows)} questions checked, {failures} problems. Data is in {os.fspath(root)}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
