"""Expose the shared PythonAnywhere WSGI entry point for managed hosts."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from deploy.pythonanywhere_wsgi import application as application
