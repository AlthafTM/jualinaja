#!/usr/bin/env python3
"""Mirror the full JualinAja repo into a deploy repo, preserving structure.

Goal: the deploy repo must be identical to AlthafTM/jualinaja in shape, so the
website behaves the same there. Only genuine build/runtime artifacts are left out
(node_modules, _site exports, local *.db, uploads). Frontend files are copied
byte-for-byte and never edited.

Also adds backend/ (WSGI entry + extracted schema) and rewrites nothing else.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

SRC = Path("/home/adminganteng21/Projects/jualinaja")
DST = Path("/home/adminganteng21/Projects/jualinaja-deploy")

# never copy these: runtime state, build output, VCS, our own artifacts
EXCLUDE_TOP = {
    ".git", "node_modules", "_site", "_site-live",
    "backend",          # ours, added separately
    "deck", "proposal",  # our deliverables, not part of the product
}
EXCLUDE_ANY = {"__pycache__", ".venv", ".DS_Store"}
EXCLUDE_SUFFIX = {".pyc", ".db", ".db-wal", ".db-shm", ".log"}


def ignore(dirpath, names):
    skipped = set()
    p = Path(dirpath)
    for n in names:
        if n in EXCLUDE_ANY:
            skipped.add(n)
        elif p == SRC and n in EXCLUDE_TOP:
            skipped.add(n)
        elif Path(n).suffix in EXCLUDE_SUFFIX:
            skipped.add(n)
    # app/uploads is runtime state
    if p == SRC / "app" and n if False else False:
        pass
    return skipped


def main() -> int:
    if not SRC.exists():
        print(f"missing {SRC}", file=sys.stderr)
        return 1

    keep_git = (DST / ".git").exists()
    if DST.exists():
        if keep_git:
            # wipe everything except .git so the remote stays configured
            for item in DST.iterdir():
                if item.name == ".git":
                    continue
                shutil.rmtree(item) if item.is_dir() else item.unlink()
        else:
            shutil.rmtree(DST)
    DST.mkdir(parents=True, exist_ok=True)

    shutil.copytree(SRC, DST, dirs_exist_ok=True, ignore=ignore,
                    ignore_dangling_symlinks=True)

    # drop runtime state that may have slipped in
    for junk in ["app/uploads", "app/bukatoko.db", "app/backups"]:
        p = DST / junk
        if p.is_dir():
            shutil.rmtree(p)
        elif p.exists():
            p.unlink()

    # add our backend/ helpers on top
    bdst = DST / "backend"
    bdst.mkdir(exist_ok=True)
    for f in ["wsgi.py", "schema.sql", "extract_schema.py"]:
        s = SRC / "backend" / f
        if s.exists():
            shutil.copy2(s, bdst / f)

    files = [f for f in DST.rglob("*") if f.is_file() and ".git" not in f.parts]
    size = sum(f.stat().st_size for f in files)
    print(f"mirrored into {DST}")
    print(f"  {len(files)} files, {size/1024/1024:.1f} MB")
    top = sorted(p.name for p in DST.iterdir() if p.name != ".git")
    print(f"  top level: {', '.join(top)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
