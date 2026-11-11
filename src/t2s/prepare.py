"""Fetch BIRD Mini-Dev (2026-10 release, SQLite) into a folder if it is not there yet.

Questions and official fixed prompts come from Hugging Face (birdsql/bird_mini_dev). The SQLite databases come
from the "BIRD Dev Complete Package" that the dataset card links to (Google Drive), with the project's own
download server as a fallback.
"""
from __future__ import annotations

import json
import sqlite3
import urllib.request
import zipfile
from pathlib import Path

from .data import DB_SUBDIR, PROMPTS_FILE, QUESTIONS_FILE

HF = "https://huggingface.co/datasets/birdsql/bird_mini_dev/resolve/main/"
FILES = {QUESTIONS_FILE: "data/mini_dev_sqlite.jsonl", PROMPTS_FILE: "baseline_inference/mini_dev_sqlite.jsonl"}
DRIVE_ID = "13VLWIwpw5E3d5DUkMvzw7hvHE67a4XkG"
FALLBACK_URL = "https://bird-bench.oss-cn-beijing.aliyuncs.com/minidev.zip"
ZIP_NAME = "bird_dev_complete_package.zip"
PREFIX = "minidev/MINIDEV/dev_databases/"
EXPECTED_DATABASES = 11


def _download_archive(archive: Path) -> None:
    try:
        import gdown

        gdown.download(id=DRIVE_ID, output=str(archive), quiet=True)
        if archive.exists() and zipfile.is_zipfile(archive):
            return
        print("Google Drive download did not produce a zip file; trying the fallback server")
    except Exception as e:
        print(f"Google Drive download failed ({type(e).__name__}: {e}); trying the fallback server")
    archive.unlink(missing_ok=True)
    urllib.request.urlretrieve(FALLBACK_URL, archive)
    if not zipfile.is_zipfile(archive):
        raise RuntimeError("Could not download the BIRD database package from either source")


def _extract_databases(archive: Path, root: Path) -> None:
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            if not info.filename.startswith(PREFIX) or info.filename.endswith(".DS_Store") or info.is_dir():
                continue
            target = (root / info.filename).resolve()
            if root.resolve() not in target.parents:
                raise RuntimeError(f"unsafe path in archive: {info.filename}")
            target.parent.mkdir(parents=True, exist_ok=True)
            with z.open(info) as src, target.open("wb") as dst:
                while chunk := src.read(1 << 20):
                    dst.write(chunk)


def ensure_data(root: Path) -> None:
    """Make sure questions, prompts and the 11 SQLite databases are under `root`."""
    root.mkdir(parents=True, exist_ok=True)
    for name, remote in FILES.items():
        if not (root / name).exists():
            print(f"Downloading {remote} from Hugging Face")
            urllib.request.urlretrieve(HF + remote, root / name)
    databases = root / DB_SUBDIR
    if len(list(databases.glob("*/*.sqlite"))) < EXPECTED_DATABASES:
        archive = root / ZIP_NAME
        if not (archive.exists() and zipfile.is_zipfile(archive)):
            print("Downloading the BIRD database package (about 0.8 GB)")
            _download_archive(archive)
        print("Extracting SQLite databases")
        _extract_databases(archive, root)
        archive.unlink(missing_ok=True)
    found = len(list(databases.glob("*/*.sqlite")))
    if found < EXPECTED_DATABASES:
        raise RuntimeError(f"Expected {EXPECTED_DATABASES} databases under {databases}, found {found}")


def verify_gold(root: Path) -> int:
    """Run every gold query once; return the number that fail or return nothing."""
    rows = [json.loads(line) for line in (root / QUESTIONS_FILE).open(encoding="utf-8") if line.strip()]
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
    print(f"{len(rows)} gold queries checked, {failures} problems")
    return failures
