"""Read-only SQLite execution with a time limit, plus helpers to show results to a model."""
from __future__ import annotations

import re
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path

_READ_ONLY_START = re.compile(r"^\s*(?:--[^\n]*\n|/\*.*?\*/|\s)*(select|with|explain|pragma\s+table_info|values)\b", re.I | re.S)


class SQLTimeout(Exception):
    pass


@dataclass
class ExecResult:
    ok: bool
    rows: list[tuple] | None = None
    columns: list[str] | None = None
    error: str | None = None
    error_type: str | None = None  # "blocked" | "timeout" | "error"
    seconds: float = 0.0


def is_read_only(sql: str) -> bool:
    """Accept a single SELECT-like statement. The connection is read-only as well; this gives a clear message."""
    body = sql.strip().rstrip(";")
    if ";" in _strip_literals(body):
        return False
    return bool(_READ_ONLY_START.match(body))


def _strip_literals(sql: str) -> str:
    return re.sub(r"'(?:[^']|'')*'|\"(?:[^\"]|\"\")*\"|`[^`]*`", "", sql)


def execute(db_path: Path, sql: str, timeout_s: float, max_rows: int | None = None) -> ExecResult:
    """Run one statement on a read-only connection. Never raises for SQL problems."""
    start = time.monotonic()
    if not is_read_only(sql):
        return ExecResult(False, error="Only a single read-only SELECT statement is allowed.", error_type="blocked")
    deadline = start + timeout_s
    try:
        con = sqlite3.connect(f"{db_path.resolve().as_uri()}?mode=ro", uri=True, check_same_thread=False)
    except sqlite3.Error as e:
        return ExecResult(False, error=str(e), error_type="error", seconds=time.monotonic() - start)

    def _guard() -> int:
        return 1 if time.monotonic() > deadline else 0

    con.set_progress_handler(_guard, 20000)
    try:
        cur = con.execute(sql)
        columns = [d[0] for d in cur.description] if cur.description else []
        rows = cur.fetchall() if max_rows is None else cur.fetchmany(max_rows + 1)
        return ExecResult(True, rows=rows, columns=columns, seconds=time.monotonic() - start)
    except sqlite3.OperationalError as e:
        if "interrupted" in str(e).lower():
            return ExecResult(False, error=f"Query exceeded the {timeout_s:.0f}s time limit.", error_type="timeout",
                              seconds=time.monotonic() - start)
        return ExecResult(False, error=str(e), error_type="error", seconds=time.monotonic() - start)
    except Exception as e:  # sqlite3.Error subclasses, malformed input
        return ExecResult(False, error=f"{type(e).__name__}: {e}", error_type="error", seconds=time.monotonic() - start)
    finally:
        con.close()


def render_rows(columns: list[str], rows: list[tuple], limit: int, cell_chars: int = 80) -> str:
    """Compact text table for the model: header, up to `limit` rows, and a truncation note."""
    def cell(v) -> str:
        s = "NULL" if v is None else str(v)
        return s if len(s) <= cell_chars else s[: cell_chars - 1] + "…"

    shown = rows[:limit]
    lines = [" | ".join(columns)]
    lines += [" | ".join(cell(v) for v in row) for row in shown]
    if len(rows) > limit:
        lines.append(f"... (more rows not shown; only the first {limit} are displayed)")
    return "\n".join(lines)
