#!/usr/bin/env python3
"""Extract the SQLite schema literal from the JualinAja server."""

from __future__ import annotations

import ast
import sqlite3
from contextlib import closing
from pathlib import Path

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "app" / "server.py"
OUT = HERE / "schema.sql"

HEADER = """-- JualinAja database schema
--
-- Generated from app/server.py by backend/extract_schema.py. Do not hand-edit.
-- The runtime initializes SQLite and applies database migrations in init_db().
-- Table count: {table_count}

"""


def main() -> int:
    module = ast.parse(SERVER.read_text(encoding="utf-8"))
    for statement in module.body:
        if isinstance(statement, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "SCHEMA" for target in statement.targets
        ):
            ddl = ast.literal_eval(statement.value).strip()
            break
    else:
        raise SystemExit("Could not locate SCHEMA in app/server.py")

    with closing(sqlite3.connect(":memory:")) as conn:
        conn.executescript(ddl)
        table_count = conn.execute(
            "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        ).fetchone()[0]
    OUT.write_text(HEADER.format(table_count=table_count) + ddl + "\n", encoding="utf-8", newline="\n")
    print(f"Verified {table_count} SQLite tables and wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
