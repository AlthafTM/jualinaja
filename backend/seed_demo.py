#!/usr/bin/env python3
"""Fill an empty cloud database with the demo sample data.

Why this exists: `init_db()` only seeds when CLOUD_MODE is off, which is correct
for production but leaves a fresh deploy with zero listings, so the site opens
empty. This script seeds on demand, and refuses to run if there is already data,
because `seed()` uses plain INSERTs and a second run would collide on primary keys.

Run on the host, from the repository root:

    python3 backend/seed_demo.py --check     # report only, change nothing
    python3 backend/seed_demo.py --apply     # seed if the database is empty

It respects the same environment variables the app does (BUKATOKO_DB,
BUKATOKO_UPLOAD_DIR), so it writes to whichever database the web app uses.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "app"
sys.path.insert(0, str(APP))


def main() -> int:
    ap = argparse.ArgumentParser(description="Seed the demo database if it is empty.")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true", help="report counts, change nothing")
    g.add_argument("--apply", action="store_true", help="seed when the database is empty")
    args = ap.parse_args()

    # Import after sys.path is set; the module reads env vars at import time.
    import server  # noqa: E402

    print(f"database : {server.DB_PATH}")
    print(f"cloud    : {server.CLOUD_MODE}")

    if not server.DB_PATH.exists():
        if args.check:
            print("status   : database file does not exist yet")
            print("next     : start the web app once, then re-run with --apply")
            return 0
        print("status   : database missing, creating schema first")
        server.init_db()

    conn = server.db()
    try:
        counts = {}
        for table in ("users", "listings", "wanted", "offers", "reviews"):
            counts[table] = conn.execute(f"SELECT COUNT(*) AS n FROM {table}").fetchone()["n"]
    finally:
        conn.close()

    print(f"counts   : listings={counts['listings']} wanted={counts['wanted']} "
          f"users={counts['users']} offers={counts['offers']} reviews={counts['reviews']}")

    if counts["listings"] > 0 or counts["wanted"] > 0:
        print("status   : already has data, nothing to do")
        print("note     : seed() uses plain INSERTs, so re-seeding would collide on ids")
        return 0

    if args.check:
        print("status   : EMPTY -- safe to seed. Re-run with --apply")
        return 0

    print("action   : seeding...")
    conn = server.db()
    try:
        server.seed(conn)
        conn.commit()
        after = {}
        for table in ("users", "listings", "wanted"):
            after[table] = conn.execute(f"SELECT COUNT(*) AS n FROM {table}").fetchone()["n"]
    finally:
        conn.close()

    print(f"done     : listings={after['listings']} wanted={after['wanted']} users={after['users']}")
    print("accounts : demo users share the password 'demo1234'")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
