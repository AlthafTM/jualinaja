import importlib.util
import json
import os
import tempfile
import threading
import unittest
from contextlib import closing, contextmanager
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen


@contextmanager
def serve(app):
    app.init_db()
    with app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler) as server:
        worker = threading.Thread(target=server.serve_forever)
        worker.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            worker.join()


def request(base, path, body=None, cookie="", method=None, extra_headers=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json", "Cookie": cookie}
    if extra_headers:
        headers.update(extra_headers)
    req = Request(base + path, data=data, headers=headers, method=method)
    try:
        response = urlopen(req, timeout=5)
    except HTTPError as error:
        response = error
    with response:
        raw = response.read()
        parsed = json.loads(raw) if raw else {}
        return response.status, parsed, response.headers


class CloudBackendTests(unittest.TestCase):
    def test_cloud_sessions_survive_restart_and_logout_revokes_them(self):
        with tempfile.TemporaryDirectory() as root:
            database = Path(root) / "persistent.db"
            config = {
                "BUKATOKO_CLOUD": "1",
                "BUKATOKO_DB": str(database),
                "BUKATOKO_UPLOAD_DIR": str(Path(root) / "uploads"),
                "BUKATOKO_SMTP_HOST": "",
            }
            source = Path(__file__).resolve().parents[1] / "app/server.py"
            spec = importlib.util.spec_from_file_location("bukatoko_cloud_test", source)
            app = importlib.util.module_from_spec(spec)
            with patch.dict(os.environ, config):
                spec.loader.exec_module(app)
            with serve(app) as base:
                for path in ("/", "/assets/app.js"):
                    with self.subTest(path=path), urlopen(base + path, timeout=5) as response:
                        self.assertEqual(response.status, 200)
                for path in ("/.gitignore", "/server.py", "/assets/", "/tests/"):
                    with self.subTest(path=path):
                        for method in ("GET", "HEAD"):
                            with self.assertRaises(HTTPError) as error:
                                urlopen(Request(base + path, method=method), timeout=5)
                            with error.exception as response:
                                self.assertEqual(response.status, 404)
                status, catalog, _ = request(base, "/api/listings")
                self.assertEqual(status, 200)
                self.assertEqual(catalog["items"], [])
                with closing(app.db()) as conn:
                    self.assertEqual(conn.execute("SELECT COUNT(*) FROM users").fetchone()[0], 0)
                status, account, headers = request(base, "/api/signup", {
                    "name": "cloud-test", "email": "cloud@example.test", "password": "test-fixture-password"
                })
                self.assertEqual(status, 200)
                self.assertNotIn("demo_verify_code", account)
                self.assertNotIn("token", account)
                cookies = headers.get_all("Set-Cookie")
                self.assertEqual(len(cookies), 2)
                self.assertTrue(all("; Secure" in value for value in cookies))
                self.assertIn("HttpOnly", next(value for value in cookies if value.startswith("bk_session=")))
                cookie = "; ".join(value.split(";", 1)[0] for value in cookies)
                status, _, _ = request(base, "/api/reset/request", {"email": "cloud@example.test"})
                self.assertEqual(status, 503)
            with serve(app) as base:
                # Direct loopback requests stand in for the TLS reverse proxy.
                status, account, _ = request(base, "/api/me", cookie=cookie)
                self.assertEqual(status, 200)
                self.assertEqual(account["name"], "cloud-test")
                status, _, _ = request(base, "/api/logout", {}, cookie)
                self.assertEqual(status, 200)
                status, account, _ = request(base, "/api/me", cookie=cookie)
                self.assertEqual(status, 200)
                self.assertIsNone(account["user"])
                status, account, headers = request(base, "/api/login", {
                    "email": "cloud@example.test", "password": "test-fixture-password"
                })
                self.assertEqual(status, 200)
                self.assertNotIn("token", account)
                self.assertIn("HttpOnly", next(value for value in headers.get_all("Set-Cookie")
                                               if value.startswith("bk_session=")))
            self.assertTrue(database.is_file())

    def test_cloud_cors_preflight_samesite_none_and_cross_origin_csrf(self):
        with tempfile.TemporaryDirectory() as root:
            database = Path(root) / "persistent.db"
            config = {
                "BUKATOKO_CLOUD": "1",
                "BUKATOKO_DB": str(database),
                "BUKATOKO_UPLOAD_DIR": str(Path(root) / "uploads"),
                "BUKATOKO_SMTP_HOST": "",
                "BUKATOKO_ALLOWED_ORIGINS": "https://althaftm.github.io",
            }
            source = Path(__file__).resolve().parents[1] / "app/server.py"
            spec = importlib.util.spec_from_file_location("bukatoko_cloud_cors_test", source)
            app = importlib.util.module_from_spec(spec)
            with patch.dict(os.environ, config):
                spec.loader.exec_module(app)
            with serve(app) as base:
                # Preflight for allowed origin succeeds with credentialed CORS headers
                status, _, headers = request(
                    base, "/api/signup", method="OPTIONS",
                    extra_headers={"Origin": "https://althaftm.github.io"},
                )
                self.assertEqual(status, 204)
                self.assertEqual(headers.get("Access-Control-Allow-Origin"), "https://althaftm.github.io")
                self.assertEqual(headers.get("Access-Control-Allow-Credentials"), "true")
                self.assertIn("X-CSRF-Token", headers.get("Access-Control-Allow-Headers", ""))

                # Disallowed origin is rejected on preflight and gets no ACAO header
                status, _, headers = request(
                    base, "/api/signup", method="OPTIONS",
                    extra_headers={"Origin": "https://evil.example"},
                )
                self.assertEqual(status, 403)
                self.assertIsNone(headers.get("Access-Control-Allow-Origin"))

                # Signup issues SameSite=None; Secure cookies and returns csrf on /api/me
                status, account, headers = request(
                    base, "/api/signup",
                    {"name": "cors-user", "email": "cors@example.test", "password": "test-fixture-password"},
                    extra_headers={"Origin": "https://althaftm.github.io"},
                )
                self.assertEqual(status, 200)
                self.assertEqual(headers.get("Access-Control-Allow-Origin"), "https://althaftm.github.io")
                cookies = headers.get_all("Set-Cookie")
                self.assertTrue(all("SameSite=None; Secure" in value for value in cookies))
                cookie = "; ".join(value.split(";", 1)[0] for value in cookies)

                status, me, headers = request(
                    base, "/api/me", cookie=cookie,
                    extra_headers={"Origin": "https://althaftm.github.io"},
                )
                self.assertEqual(status, 200)
                self.assertTrue(me.get("csrf"))

                # Authenticated cross-origin write without X-CSRF-Token is rejected, with token succeeds
                wanted_payload = {
                    "title": "Kamera mirrorless",
                    "category": "Elektronik",
                    "price_min": 2000000,
                    "price_max": 4000000,
                    "city": "Bandung",
                    "note": "Cari kondisi mulus",
                }
                status, _, _ = request(
                    base, "/api/wanted", wanted_payload, cookie=cookie,
                    extra_headers={"Origin": "https://althaftm.github.io"},
                )
                self.assertEqual(status, 403)
                status, created, _ = request(
                    base, "/api/wanted", wanted_payload, cookie=cookie,
                    extra_headers={
                        "Origin": "https://althaftm.github.io",
                        "X-CSRF-Token": me["csrf"],
                    },
                )
                self.assertEqual(status, 201)
                self.assertTrue(created.get("id"))

                # WSGI adapter also dispatches OPTIONS preflight without returning 501
                import io
                import sys
                app_dir = str(Path(__file__).resolve().parents[1] / "app")
                sys.path.insert(0, app_dir)
                try:
                    with patch.dict(os.environ, config):
                        wsgi_spec = importlib.util.spec_from_file_location(
                            "bukatoko_wsgi_cors_test", Path(app_dir) / "wsgi_adapter.py"
                        )
                        wsgi_mod = importlib.util.module_from_spec(wsgi_spec)
                        with patch.dict(sys.modules, {"server": app}):
                            wsgi_spec.loader.exec_module(wsgi_mod)
                    captured = {}
                    def start_response(status_line, resp_headers):
                        captured["status"] = status_line
                        captured["headers"] = dict(resp_headers)
                    wsgi_mod.application({
                        "REQUEST_METHOD": "OPTIONS",
                        "PATH_INFO": "/api/signup",
                        "QUERY_STRING": "",
                        "HTTP_ORIGIN": "https://althaftm.github.io",
                        "REMOTE_ADDR": "127.0.0.1",
                        "wsgi.input": io.BytesIO(b""),
                    }, start_response)
                    self.assertTrue(captured["status"].startswith("204"))
                    self.assertEqual(captured["headers"].get("Access-Control-Allow-Origin"), "https://althaftm.github.io")
                finally:
                    sys.path.remove(app_dir)
