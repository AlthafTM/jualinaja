import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class BackendDeployTests(unittest.TestCase):
    def test_cloud_seed_is_opt_in_and_does_not_create_login_accounts(self):
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory)
            env = {**os.environ, "JUALINAJA_STATE": directory, "BUKATOKO_CLOUD": "0"}
            env.pop("BUKATOKO_DB", None)

            def run(*args):
                return subprocess.check_output([sys.executable, *args], cwd=ROOT, env=env, text=True)

            database = state / "bukatoko.db"
            run("backend/seed_demo.py", "--check")
            self.assertFalse(database.exists())
            run("-c", "from backend.wsgi import application; assert callable(application)")
            run("backend/seed_demo.py", "--check")
            with closing(sqlite3.connect(database)) as conn:
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM users").fetchone()[0], 0)

            run("backend/seed_demo.py", "--apply")
            self.assertIn("already contains data", run("backend/seed_demo.py", "--apply"))
            with closing(sqlite3.connect(database)) as conn:
                users = conn.execute("SELECT email, pass_hash, role FROM users").fetchall()
                self.assertGreater(len(users), 0)
                for email, password_hash, role in users:
                    self.assertTrue(email.endswith("@example.invalid"))
                    self.assertEqual(password_hash, "")
                    self.assertEqual(role, "user")
                self.assertGreater(conn.execute("SELECT COUNT(*) FROM listings").fetchone()[0], 0)
                self.assertGreater(conn.execute("SELECT COUNT(*) FROM wanted").fetchone()[0], 0)
