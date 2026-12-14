#!/usr/bin/env python3
"""Offline tests for dakit. No request leaves this machine: a tiny local HTTP
server stands in for a data source, and a guard test proves that a request to
a real host is refused inside a test run.

    python3 tests/test_dakit.py
"""
import http.server
import json
import os
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

HOME = tempfile.mkdtemp(prefix="dakit-test-")
os.environ["DATA_ACCESS_HOME"] = HOME                 # never touch the real config, cache or stop files
os.environ["DATA_ACCESS_CONFIG"] = str(Path(HOME) / "config.json")
os.environ.pop("DATA_ACCESS_LIVE_TESTS", None)
Path(HOME, "config.json").write_text(json.dumps({
    "contact": "https://example.org/contact",
    "identities": {"academic": {"email": "someone@university.example"}, "hobby": {"email": "alias@example.org"}},
}))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import dakit  # noqa: E402

HITS = []


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        HITS.append((self.path, self.headers.get("User-Agent"), time.monotonic()))
        code = int(self.path.strip("/").split("/")[0] or 200)
        self.send_response(code)
        self.end_headers()
        self.wfile.write(f"reply {code} {len(HITS)}".encode())

    def log_message(self, *a):
        pass


SRV = http.server.HTTPServer(("127.0.0.1", 0), Handler)      # one local stand-in source for every test
threading.Thread(target=SRV.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{SRV.server_address[1]}"


class T(unittest.TestCase):
    base = BASE

    def setUp(self):
        HITS.clear()
        dakit.resume("127.0.0.1")
        self.c = dakit.PoliteClient("TestProj", "1.0", min_interval=0.2, cache_dir=tempfile.mkdtemp())

    def test_user_agent_names_project_and_contact(self):
        self.c.get(self.base + "/200/ua")
        ua = HITS[0][1]
        self.assertIn("TestProj/1.0", ua)
        self.assertIn("https://example.org/contact", ua)

    def test_cache_avoids_second_request(self):
        a = self.c.get(self.base + "/200/x", ttl=60)
        b = self.c.get(self.base + "/200/x", ttl=60)
        self.assertEqual(a, b)
        self.assertEqual(len(HITS), 1)

    def test_throttle_spaces_requests(self):
        self.c.get(self.base + "/200/a", ttl=0)
        self.c.get(self.base + "/200/b", ttl=0)
        self.assertGreaterEqual(HITS[1][2] - HITS[0][2], 0.18)

    def test_403_stops_everything_until_resume(self):
        with self.assertRaises(dakit.Refused):
            self.c.get(self.base + "/403/a")
        with self.assertRaises(dakit.Stopped):
            self.c.get(self.base + "/200/b")
        self.assertEqual(len(HITS), 1, "no request may go out after a refusal")
        # the stop survives a new client (a restart)
        c2 = dakit.PoliteClient("TestProj", "1.0", cache_dir=tempfile.mkdtemp())
        with self.assertRaises(dakit.Stopped):
            c2.get(self.base + "/200/c")
        self.assertTrue(dakit.resume("127.0.0.1"))
        self.c.get(self.base + "/200/d")
        self.assertEqual(len(HITS), 2)

    def test_429_stops_too(self):
        with self.assertRaises(dakit.Refused):
            self.c.get(self.base + "/429/a")
        self.assertIn("127.0.0.1", dakit.stopped_hosts())

    def test_stale_copy_served_while_stopped(self):
        self.c.get(self.base + "/200/s", ttl=0)
        with self.assertRaises(dakit.Refused):
            self.c.get(self.base + "/403/t")
        self.assertTrue(self.c.get(self.base + "/200/s", ttl=0).startswith(b"reply 200"))

    def test_repeated_server_errors_stop(self):
        for i in range(3):
            with self.assertRaises(Exception):
                self.c.get(self.base + f"/503/{i}", ttl=0)
        with self.assertRaises(dakit.Stopped):
            self.c.get(self.base + "/200/after")

    def test_stop_file_drops_query_strings(self):
        with self.assertRaises(dakit.Refused):
            self.c.get(self.base + "/403/x?api_key=SECRET123")
        text = json.dumps(dakit.stopped_hosts())
        self.assertNotIn("SECRET123", text)

    def test_no_live_request_in_a_test_run(self):
        c = dakit.PoliteClient("TestProj", "1.0", cache_dir=tempfile.mkdtemp())
        with self.assertRaises(dakit.OfflineError):
            c.get("https://example.org/never")

    def test_offline_switch(self):
        os.environ["DATA_ACCESS_OFFLINE"] = "1"
        try:
            self.assertFalse(dakit.live_allowed("example.org"))
            self.assertTrue(dakit.live_allowed("127.0.0.1"))
        finally:
            del os.environ["DATA_ACCESS_OFFLINE"]


class Keys(unittest.TestCase):
    def test_env_then_dotenv(self):
        d = Path(tempfile.mkdtemp())
        (d / ".env").write_text("# comment\nexport ZZ_TEST_SOURCE_API_KEY='abc123'\n")
        self.assertEqual(dakit.get_key("zz-test-source", dotenv=str(d / ".env")), "abc123")
        os.environ["ZZ_TEST_SOURCE_API_KEY"] = "fromenv"
        try:
            self.assertEqual(dakit.get_key("zz-test-source", dotenv=str(d / ".env")), "fromenv")
        finally:
            del os.environ["ZZ_TEST_SOURCE_API_KEY"]

    def test_missing_key_message_has_no_value(self):
        with self.assertRaises(dakit.KeyNotFound) as cm:
            dakit.get_key("zz-no-such-source", dotenv="/nonexistent/.env")
        self.assertIn("keystore.sh set zz-no-such-source", str(cm.exception))

    def test_bad_names_refused(self):
        for bad in ("a b", "x;rm", "", "a" * 65):
            with self.assertRaises(ValueError):
                dakit.get_key(bad)


class Identity(unittest.TestCase):
    def test_purposes(self):
        self.assertEqual(dakit.identity_for("academic")["email"], "someone@university.example")
        self.assertEqual(dakit.identity_for("hobby")["email"], "alias@example.org")
        with self.assertRaises(LookupError):
            dakit.identity_for("commercial")      # not configured: refuse, never fall back to academic
        with self.assertRaises(ValueError):
            dakit.identity_for("whatever")


class Register(unittest.TestCase):
    def test_complete_and_incomplete(self):
        full = "### Good source\n" + "".join(f"- **{f}:** something\n" for f in dakit.REGISTER_FIELDS)
        part = "### Half source\n- **Provider:** X\n- **Licence:** ?\n"
        d = Path(tempfile.mkdtemp())
        (d / "r.md").write_text(full + "\n" + part)
        probs = dakit.check_register(d / "r.md")
        self.assertTrue(all(p.startswith("Half source") for p in probs))
        self.assertIn("Half source: field 'Licence' is empty", probs)
        (d / "ok.md").write_text(full)
        self.assertEqual(dakit.check_register(d / "ok.md"), [])

    def test_example_register_is_complete(self):
        ex = Path(__file__).resolve().parent.parent / "examples" / "register-example.md"
        self.assertEqual(dakit.check_register(ex), [])


class SecretsStayOutOfCache(unittest.TestCase):
    FAKE = "FAKEKEY0123456789abcdefFAKEKEY99"

    def setUp(self):
        dakit.resume("127.0.0.1")

    def _all_bytes_under(self, d):
        out = []
        for f in Path(d).rglob("*"):
            out.append(f.name.encode())
            if f.is_file():
                out.append(f.read_bytes())
        return b"\n".join(out)

    def test_key_in_url_does_not_change_or_leak_into_cache(self):
        import hashlib
        os.environ["ZZ_FAKE_SOURCE_API_KEY"] = self.FAKE
        try:
            key = dakit.get_key("zz-fake-source", dotenv="/nonexistent/.env")   # registers the value as a secret
        finally:
            del os.environ["ZZ_FAKE_SOURCE_API_KEY"]
        cache = tempfile.mkdtemp()
        c = dakit.PoliteClient("TestProj", "1.0", min_interval=0, cache_dir=cache)
        base = BASE + "/200/dem?south=1&north=2"
        with_key = f"{base}&API_Key={key}"            # OpenTopography's spelling: caught by name
        with_odd = f"{base}&k={key}"                  # an unhelpful name: caught by value
        with_token = f"{base}&token=OTHERSECRET42"    # not from get_key: caught by name
        self.assertEqual(c._cache_path(with_key), c._cache_path(base))
        self.assertEqual(c._cache_path(with_odd), c._cache_path(base))
        self.assertEqual(c._cache_path(with_token), c._cache_path(base))
        c.get(with_key, ttl=60)
        blob = self._all_bytes_under(cache)
        for needle in (self.FAKE, hashlib.sha256(self.FAKE.encode()).hexdigest()[:32],
                       hashlib.sha256(with_key.encode()).hexdigest()[:32]):
            self.assertNotIn(needle.encode(), blob)
        self.assertNotIn(self.FAKE, dakit.strip_secrets(with_key))

    def test_ordinary_params_still_matter(self):
        c = dakit.PoliteClient("TestProj", "1.0", cache_dir=tempfile.mkdtemp())
        self.assertNotEqual(c._cache_path("http://h/x?south=1"), c._cache_path("http://h/x?south=2"))
        self.assertEqual(dakit.strip_secrets("http://h/x?a=1&apikey=Z&b=2"), "http://h/x?a=1&b=2")

    def test_stop_file_holds_no_key(self):
        c = dakit.PoliteClient("TestProj", "1.0", cache_dir=tempfile.mkdtemp())
        with self.assertRaises(dakit.Refused):
            c.get(BASE + f"/403/z?API_Key={self.FAKE}")
        self.assertNotIn(self.FAKE.encode(), self._all_bytes_under(dakit.STATE_DIR))
        dakit.resume("127.0.0.1")


if __name__ == "__main__":
    unittest.main(verbosity=1)
