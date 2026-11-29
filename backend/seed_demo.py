#!/usr/bin/env python3
"""Add sample listings and wanted posts to an initialized empty cloud database."""

from __future__ import annotations

import argparse
import os
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TABLES = ("users", "listings", "wanted", "offers", "reviews")


def counts(conn: sqlite3.Connection) -> dict[str, int]:
    return {table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] for table in TABLES}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="report counts without writing")
    mode.add_argument("--apply", action="store_true", help="add samples to an empty database")
    args = parser.parse_args()

    state = Path(os.environ.get("JUALINAJA_STATE") or (Path.home() / ".bukatoko"))
    os.environ.setdefault("BUKATOKO_DB", str(state / "bukatoko.db"))
    os.environ["BUKATOKO_CLOUD"] = "1"
    sys.path.insert(0, str(ROOT / "app"))
    import server

    database = server.DB_PATH.resolve()
    print(f"Database: {database}")
    if not database.is_file():
        print("Start the web app to initialize its database before seeding.")
        return 0 if args.check else 1

    access = "ro" if args.check else "rw"
    with closing(sqlite3.connect(f"{database.as_uri()}?mode={access}", uri=True, timeout=10)) as conn:
        if args.apply:
            conn.execute("PRAGMA foreign_keys=ON")
            conn.execute("BEGIN IMMEDIATE")
        with conn:
            before = counts(conn)
            print("Current rows:", before)
            if any(before.values()):
                print("Database already contains data.")
                return 0
            if args.apply:
                server.seed(conn, demo_login=False)
                print("Rows after seeding:", counts(conn))
            else:
                print("Database is empty.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
