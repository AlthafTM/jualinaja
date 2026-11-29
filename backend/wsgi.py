"""WSGI entrypoint for JualinAja on PythonAnywhere.

This module is what you point the PythonAnywhere web app at. It reuses the
existing application object from app/wsgi_adapter.py so there is exactly one
implementation of the app, not a second copy that drifts.

Setup on PythonAnywhere (free plan is enough):

  1. Upload the repo (or git clone) to ~/jualinaja
  2. Create a web app: Manual configuration, Python 3.10+
  3. Set the WSGI file to this file's contents, or add ~/jualinaja/backend to
     sys.path and `from backend.wsgi import application`
  4. Add these environment variables in the web app config, or keep the
     defaults set below
  5. Reload, then open /api/me -- it must answer as a guest session

Layout on the host (created automatically, outside the repo so a redeploy
does not wipe data):

    ~/.jualinaja/bukatoko.db      SQLite database
    ~/.jualinaja/uploads/         uploaded photos and avatars

Why the database lives outside the repo: PythonAnywhere redeploys replace the
code directory. Anything you want to survive a redeploy must not sit inside it.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

# --- 1. state directory, outside the code tree -------------------------------
STATE = Path(os.environ.get("JUALINAJA_STATE") or (Path.home() / ".jualinaja"))
STATE.mkdir(mode=0o700, exist_ok=True)
(STATE / "uploads").mkdir(mode=0o700, exist_ok=True)

# --- 2. configuration --------------------------------------------------------
# CLOUD=1 turns on the Secure cookie flag and stops the demo mail fallback.
# Demo mail would print verification codes to stderr, which is useless in a
# WSGI worker and leaks codes into the server log.
os.environ.setdefault("BUKATOKO_CLOUD", "1")
os.environ.setdefault("BUKATOKO_DB", str(STATE / "bukatoko.db"))
os.environ.setdefault("BUKATOKO_UPLOAD_DIR", str(STATE / "uploads"))
# The free plan blocks outbound connections, so SMTP cannot deliver. Without
# SMTP the app never blocks signup on verification, it returns the code in the
# response for the demo, which is what we want for a judged demo account.
os.environ.setdefault("BUKATOKO_DEMO_MAIL", "1")
os.environ.setdefault("BUKATOKO_SMTP_HOST", "")

# --- 3. import the real application -----------------------------------------
ROOT = Path(__file__).resolve().parent.parent
APP_DIR = ROOT / "app"
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from server import init_db          # noqa: E402
from wsgi_adapter import application as application  # noqa: E402,F401

# Create tables and seed sample data on the first request after a deploy.
init_db()
