#!/usr/bin/env python3
"""Export a committed JualinAja source tree into a new deployment directory."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new directory for the deployment copy")
    args = parser.parse_args()
    destination = args.destination.resolve()

    with tempfile.TemporaryFile() as archive:
        subprocess.run(
            ["git", "-c", "core.autocrlf=false", "archive", "--format=zip", "HEAD"],
            cwd=ROOT, stdout=archive, check=True,
        )
        archive.seek(0)
        try:
            destination.mkdir(parents=True)
        except FileExistsError:
            parser.error(f"destination already exists: {destination}")
        with zipfile.ZipFile(archive) as source:
            source.extractall(destination)
    print(f"Exported committed source to {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
