#!/usr/bin/env python3
"""Extract the schema out of app/server.py into a standalone schema.sql.

The DDL lives inline in the server as a single string constant (SCHEMA). This
script pulls it out verbatim so the database can be created, inspected and
reviewed without importing a 2,352-line module.

Run from the repo root:  python3 backend/extract_schema.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SERVER = ROOT / "app" / "server.py"
OUT = HERE / "schema.sql"

HEADER = """-- JualinAja database schema
--
-- Generated from app/server.py by backend/extract_schema.py. Do not hand-edit:
-- the server is the source of truth and runs this same DDL on first start.
-- Table count: {n_tables}
--
-- Database engine: SQLite 3 (stdlib sqlite3). Portable to PostgreSQL with the
-- usual changes (AUTOINCREMENT, the ? placeholder, partial indexes are supported
-- by both, but CREATE UNIQUE INDEX ... WHERE works identically only on SQLite
-- and PostgreSQL 9.5+).

"""


def main() -> int:
    if not SERVER.exists():
        print(f"missing {SERVER}", file=sys.stderr)
        return 1

    src = SERVER.read_text(encoding="utf8")

    # The schema is assigned to a module-level constant. Find it and parse the
    # triple-quoted literal without importing the module (import has side effects).
    m = re.search(r'^SCHEMA\s*=\s*"""(.*?)"""', src, re.S | re.M)
    if not m:
        # fall back to any triple-quoted string containing CREATE TABLE users
        m = re.search(r'"""(.*?CREATE TABLE IF NOT EXISTS users.*?)"""', src, re.S)
    if not m:
        print("could not locate the schema literal in server.py", file=sys.stderr)
        return 1

    ddl = m.group(1)
    # de-indent
    lines = ddl.split("\n")
    indents = [len(l) - len(l.lstrip()) for l in lines if l.strip()]
    pad = min(indents) if indents else 0
    ddl = "\n".join(l[pad:] if l.strip() else "" for l in lines).strip()

    n_tables = len(re.findall(r"CREATE TABLE", ddl))
    OUT.write_text(HEADER.format(n_tables=n_tables) + ddl + "\n", encoding="utf8")

    print(f"WROTE {OUT}")
    print(f"  {OUT.stat().st_size:,} bytes")
    print(f"  CREATE TABLE      : {n_tables}")
    print(f"  CREATE INDEX      : {len(re.findall(r'CREATE (?:UNIQUE )?INDEX', ddl))}")
    print(f"  statements (;)    : {ddl.count(';')}")

    # sanity: does it execute against a scratch database?
    import sqlite3
    import tempfile

    with tempfile.NamedTemporaryFile(suffix=".db", delete=True) as f:
        conn = sqlite3.connect(f.name)
        try:
            conn.executescript(ddl)
            got = [r[0] for r in conn.execute(
                "select name from sqlite_master where type='table' "
                "and name not like 'sqlite_%' order by name")]
            idx = [r[0] for r in conn.execute(
                "select name from sqlite_master where type='index' "
                "and name not like 'sqlite_%' order by name")]
            print(f"\n  verified on scratch DB: {len(got)} tables, {len(idx)} indexes")
            print(f"  tables: {', '.join(got)}")
        except sqlite3.Error as e:
            print(f"\n  SCHEMA FAILED TO EXECUTE: {e}", file=sys.stderr)
            return 1
        finally:
            conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
