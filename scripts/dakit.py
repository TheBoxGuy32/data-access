#!/usr/bin/env python3
"""dakit: the small, dependency-free toolkit behind the data-access skill.

Use it as a library in a project:

    import sys; sys.path.insert(0, "/path/to/data-access/scripts")
    from dakit import get_key, PoliteClient

    key = get_key("opentopography")                 # Keychain, env var or .env
    web = PoliteClient("CheesmanSim", "0.1")       # honest User-Agent, cache, throttle, stop-on-refusal
    data = web.get("https://example.org/data.json", ttl=3600)

or from the command line:

    python3 dakit.py check-key NAME         "found, N characters" (never the key)
    python3 dakit.py config                 show the local config (identities, contact, register path)
    python3 dakit.py identity PURPOSE       which identity to use: academic | hobby | commercial
    python3 dakit.py register-check FILE    every source in a register has every field filled
    python3 dakit.py status                 which hosts are stopped after a refusal
    python3 dakit.py resume HOST            a person lets requests to HOST start again

Python 3.8+, standard library only, so it runs anywhere Claude can run a script.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

__version__ = "0.1.0"

CONFIG_DIR = Path(os.environ.get("DATA_ACCESS_HOME", Path.home() / ".config" / "data-access"))
CONFIG_FILE = Path(os.environ.get("DATA_ACCESS_CONFIG", CONFIG_DIR / "config.json"))
STATE_DIR = CONFIG_DIR / "state"
KEYCHAIN_PREFIX = "data-access."
KEYCHAIN_ACCOUNT = "data-access"


# --------------------------------------------------------------------------- config

def load_config() -> dict:
    """The local, personal config. Never part of the repo; config.example.json is the template."""
    if not CONFIG_FILE.exists():
        return {}
    return json.loads(CONFIG_FILE.read_text())


def identity_for(purpose: str) -> dict:
    """Pick the identity for a sign-up by purpose.

    academic   - research, teaching, academic programmes: the institutional email.
    hobby      - personal projects where academic status opens no door: an alias.
    commercial - business work: the business identity. Never an academic licence.
    """
    purpose = purpose.lower().strip()
    if purpose not in ("academic", "hobby", "commercial"):
        raise ValueError("purpose must be academic, hobby or commercial")
    ident = load_config().get("identities", {}).get(purpose)
    if not ident or not ident.get("email"):
        raise LookupError(f"no '{purpose}' identity in {CONFIG_FILE}; copy config.example.json and fill it in")
    return ident


# --------------------------------------------------------------------------- keys

class KeyNotFound(LookupError):
    pass


def _valid_name(name: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,64}", name):
        raise ValueError(f"bad key name {name!r}")
    return name


def _env_var_name(name: str) -> str:
    return re.sub(r"[^A-Z0-9]", "_", name.upper()) + "_API_KEY"


def _from_keychain(name: str):
    if sys.platform != "darwin":
        return None
    try:
        out = subprocess.run(
            ["security", "find-generic-password", "-s", KEYCHAIN_PREFIX + name, "-a", KEYCHAIN_ACCOUNT, "-w"],
            capture_output=True, text=True, timeout=20,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return out.stdout.rstrip("\n") if out.returncode == 0 and out.stdout.strip() else None


def _from_dotenv(var: str, dotenv: Path):
    if not dotenv.exists():
        return None
    for line in dotenv.read_text().splitlines():
        line = line.strip()
        if line.startswith("export "):
            line = line[7:].lstrip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        if k.strip() == var:
            v = v.strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
                v = v[1:-1]
            return v or None
    return None


# Values handed out by get_key in this process. Kept in memory only, so that a
# key placed in a URL can be recognised and stripped from cache names; never
# written anywhere.
_KNOWN_SECRETS = set()

SECRET_PARAM_NAMES = {
    "api_key", "apikey", "api-key", "key", "token", "access_token", "auth", "auth_token",
    "authorization", "client_secret", "secret", "password", "passwd", "pwd", "sig",
    "signature", "x-api-key", "subscription-key", "subscription_key", "app_key", "appkey",
}


def is_secret_param(name: str, value: str) -> bool:
    """True if a query parameter looks like a credential: by name (api_key, token,
    anything ending in key/token/secret/password), or because its value is a key
    that get_key returned in this process."""
    n = name.lower()
    if n in SECRET_PARAM_NAMES or re.search(r"(key|token|secret|password|signature)$", n):
        return True
    return value in _KNOWN_SECRETS


def strip_secrets(url: str) -> str:
    """The URL with credential parameters removed: for cache names, logs and messages."""
    parts = urllib.parse.urlsplit(url)
    if not parts.query:
        return url
    q = [(k, v) for k, v in urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
         if not is_secret_param(k, v)]
    return parts._replace(query=urllib.parse.urlencode(q)).geturl()


def get_key(name: str, env_var: str = None, dotenv: str = ".env") -> str:
    """Return the API key for source NAME, looked up in this order:

    1. the environment variable (default NAME_API_KEY, e.g. OPENTOPOGRAPHY_API_KEY),
       so a server, a container or a CI job can supply it;
    2. the macOS login Keychain item "data-access.NAME" (stored by keystore.sh);
    3. a .env file (default ./.env), for machines without a Keychain.

    Never print, log or write the returned value.
    """
    _valid_name(name)
    var = env_var or _env_var_name(name)
    v = os.environ.get(var) or _from_keychain(name) or _from_dotenv(var, Path(dotenv))
    if v:
        _KNOWN_SECRETS.add(v)
    if not v:
        raise KeyNotFound(
            f"no key for {name}: set {var}, or run `keystore.sh set {name}` in Terminal, or add {var}=... to {dotenv}"
        )
    return v


def key_source(name: str, env_var: str = None, dotenv: str = ".env") -> str:
    """Where get_key would find the key: env, keychain, dotenv or none. Never the key itself."""
    var = env_var or _env_var_name(_valid_name(name))
    if os.environ.get(var):
        return "env"
    if _from_keychain(name):
        return "keychain"
    if _from_dotenv(var, Path(dotenv)):
        return "dotenv"
    return "none"


# --------------------------------------------------------------------------- polite client

class OfflineError(RuntimeError):
    """A request would have gone to a live source while live requests are switched off."""


class Stopped(RuntimeError):
    """The source refused us earlier; no request goes out until a person resumes it."""


class Refused(RuntimeError):
    """The source said no (401, 403, 418, 429, 451...). Requests to it are now stopped."""


def _in_test_run() -> bool:
    return any(m in sys.modules for m in ("pytest", "unittest"))


LOOPBACK = {"localhost", "127.0.0.1", "::1"}


def live_allowed(host: str = None) -> bool:
    """Requests to this machine (localhost) are always allowed. Live requests are off when DATA_ACCESS_OFFLINE=1, and off inside a test run
    (pytest or unittest loaded) unless DATA_ACCESS_LIVE_TESTS=1 says this test is
    meant to touch the real source. Test runs that hammer real servers are how
    a home address gets blocked."""
    if host in LOOPBACK:
        return True
    if os.environ.get("DATA_ACCESS_OFFLINE") == "1":
        return False
    if _in_test_run() and os.environ.get("DATA_ACCESS_LIVE_TESTS") != "1":
        return False
    return True


def _host(url: str) -> str:
    return urllib.parse.urlsplit(url).hostname or "unknown"


def _stop_file(host: str) -> Path:
    return STATE_DIR / "stopped" / (re.sub(r"[^A-Za-z0-9.-]", "_", host) + ".json")


def stopped_hosts() -> dict:
    d = STATE_DIR / "stopped"
    out = {}
    if d.exists():
        for f in sorted(d.glob("*.json")):
            try:
                out[f.stem] = json.loads(f.read_text())
            except ValueError:
                out[f.stem] = {"note": "unreadable stop file: still counts as stopped"}
    return out


def resume(host: str) -> bool:
    f = _stop_file(host)
    if f.exists():
        f.unlink()
        return True
    return False


class PoliteClient:
    """HTTP GET with the manners that keep a home address from being blocked.

    - an honest User-Agent naming the project and a contact;
    - an on-disk cache: a fresh enough copy is used instead of a request;
    - a minimum gap between requests to the same host;
    - stop on refusal: one 401/403/418/429/451 (or `max_failures` network errors
      or 5xx in a row) stops every request to that host, saved across restarts,
      until a person runs `dakit.py resume HOST`. No automatic retry, ever;
    - no live requests in test runs (see live_allowed).
    """

    STOP_STATUSES = {401, 403, 418, 429, 451}

    def __init__(self, project: str, version: str = "0", purpose: str = None, contact: str = None,
                 min_interval: float = 1.0, cache_dir: str = None, max_failures: int = 3,
                 timeout: float = 60):
        cfg = load_config()
        contact = contact or cfg.get("contact")
        if not contact:
            raise LookupError(f"no contact (a URL or email) for the User-Agent: set 'contact' in {CONFIG_FILE} or pass contact=")
        purpose = purpose or cfg.get("default_purpose", "non-commercial research and teaching")
        self.user_agent = f"{project}/{version} ({purpose}; {contact}) dakit/{__version__}"
        self.min_interval = min_interval
        self.max_failures = max_failures
        self.timeout = timeout
        self.cache_dir = Path(cache_dir) if cache_dir else CONFIG_DIR / "cache" / re.sub(r"\W", "_", project)
        self._last = {}
        self._fails = {}

    # cache ------------------------------------------------------------------
    def _cache_path(self, url: str) -> Path:
        # Secrets never reach the hash: the same request with or without a key
        # has the same cache file, and the file name reveals nothing about the key.
        return self.cache_dir / (hashlib.sha256(strip_secrets(url).encode()).hexdigest()[:32] + ".bin")

    def cached(self, url: str, ttl: float = None):
        p = self._cache_path(url)
        if p.exists() and (ttl is None or time.time() - p.stat().st_mtime < ttl):
            return p.read_bytes()
        return None

    def _store(self, url: str, body: bytes):
        p = self._cache_path(url)
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        tmp.write_bytes(body)
        os.replace(tmp, p)

    # request ----------------------------------------------------------------
    def get(self, url: str, ttl: float = 3600, headers: dict = None, use_stale_on_stop: bool = True) -> bytes:
        """Return the body for URL, from the cache if younger than ttl seconds.

        Secrets belong in `headers` (e.g. {"X-Api-Key": key}), not in the URL,
        because the URL names the cache file and may appear in error messages.
        """
        fresh = self.cached(url, ttl)
        if fresh is not None:
            return fresh
        host = _host(url)
        sf = _stop_file(host)
        if sf.exists():
            stale = self.cached(url) if use_stale_on_stop else None
            if stale is not None:
                return stale
            raise Stopped(f"{host} is stopped after a refusal ({sf}); a person resumes it with: dakit.py resume {host}")
        if not live_allowed(host):
            raise OfflineError(f"live request to {host} blocked (offline or test run); use a cached copy or a fixture")
        gap = self.min_interval - (time.monotonic() - self._last.get(host, -1e9))
        if gap > 0:
            time.sleep(gap)
        req = urllib.request.Request(url, headers={"User-Agent": self.user_agent, **(headers or {})})
        self._last[host] = time.monotonic()
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                body = r.read()
        except urllib.error.HTTPError as e:
            snippet = e.read(300).decode("utf-8", "replace") if e.fp else ""
            if e.code in self.STOP_STATUSES:
                self._stop(host, e.code, snippet, url)
                raise Refused(f"{host} answered {e.code}; every request to it is now stopped. First words: {snippet[:120]!r}")
            if e.code >= 500:
                self._fail(host, f"HTTP {e.code}", url)
            raise
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            self._fail(host, repr(e), url)
            raise
        self._fails[host] = 0
        self._store(url, body)
        return body

    def get_json(self, url: str, **kw):
        return json.loads(self.get(url, **kw))

    def _fail(self, host, what, url):
        self._fails[host] = self._fails.get(host, 0) + 1
        if self._fails[host] >= self.max_failures:
            self._stop(host, None, f"{self._fails[host]} failures in a row; last: {what}", url)

    def _stop(self, host, status, snippet, url):
        f = _stop_file(host)
        f.parent.mkdir(parents=True, exist_ok=True)
        safe_url = urllib.parse.urlsplit(url)._replace(query="").geturl()   # queries may hold keys
        f.write_text(json.dumps({"host": host, "status": status, "first_words": snippet[:300],
                                 "url": safe_url, "when": time.strftime("%Y-%m-%d %H:%M:%S %z")}, indent=1))


# --------------------------------------------------------------------------- register

REGISTER_FIELDS = [
    "Provider", "What it gives", "Used by", "Data URL", "Terms URL", "Access", "Identity",
    "Sign-up steps", "Automated sign-up", "Automated use", "Rate limits", "Licence",
    "Attribution", "Bulk or mirror", "Fit", "Status", "Key name", "Checked",
]
_EMPTY = re.compile(r"^\s*(|\?+|tbd|todo|to check|unknown)\s*$", re.I)


def parse_register(text: str) -> dict:
    """Sources are '### Name' headings, each followed by '- **Field:** value' lines."""
    sources, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"^###\s+(.+?)\s*$", line)
        if m:
            cur = sources.setdefault(m.group(1), {})
            continue
        m = re.match(r"^\s*[-*]\s+\*\*(.+?):\*\*\s*(.*)$", line)
        if m and cur is not None:
            cur[m.group(1).strip()] = m.group(2).strip()
    return sources


def check_register(path: str) -> list:
    """Return a list of problems; empty means every source has every field filled."""
    sources = parse_register(Path(path).read_text())
    problems = [] if sources else ["no sources found (expected '### Name' headings)"]
    for name, fields in sources.items():
        for f in REGISTER_FIELDS:
            if f not in fields:
                problems.append(f"{name}: missing field '{f}'")
            elif _EMPTY.match(fields[f]):
                problems.append(f"{name}: field '{f}' is empty")
    return problems


# --------------------------------------------------------------------------- CLI

def _mask(email: str) -> str:
    if not email:
        return "(not set)"
    user, _, dom = email.partition("@")
    return (user[:2] + "…@" + dom) if dom else "(set)"


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    cmd = a.pop(0) if a else "help"
    if cmd == "check-key" and a:
        try:
            v = get_key(a[0])
        except KeyNotFound:
            print("not found")
            return 1
        print(f"found, {len(v)} characters (from {key_source(a[0])})")
        return 0
    if cmd == "config":
        cfg = load_config()
        if not cfg:
            print(f"no config at {CONFIG_FILE}; copy config.example.json there and fill it in")
            return 1
        print(f"config: {CONFIG_FILE}")
        for k, ident in cfg.get("identities", {}).items():
            print(f"  {k:<10} {_mask(ident.get('email', ''))}  {ident.get('note', '')}")
        print(f"  contact    {cfg.get('contact', '(not set)')}")
        print(f"  register   {cfg.get('register', '(not set)')}")
        return 0
    if cmd == "identity" and a:
        ident = identity_for(a[0])
        print(json.dumps(ident, indent=1))
        return 0
    if cmd == "register-check":
        path = a[0] if a else load_config().get("register")
        if not path:
            print("give a register file, or set 'register' in the config")
            return 2
        probs = check_register(path)
        n = len(parse_register(Path(path).read_text()))
        if probs:
            print(f"{n} sources, {len(probs)} problems:")
            print("\n".join("  " + p for p in probs))
            return 1
        print(f"{n} sources, every field filled")
        return 0
    if cmd == "status":
        s = stopped_hosts()
        print("no host is stopped" if not s else "\n".join(
            f"STOPPED {h}: {v.get('status')} at {v.get('when')}: {v.get('first_words', '')[:100]!r}" for h, v in s.items()))
        print("live requests:", "allowed" if live_allowed() else "OFF")
        return 0
    if cmd == "resume" and a:
        print(f"resumed {a[0]}" if resume(a[0]) else f"{a[0]} was not stopped")
        return 0
    print(__doc__)
    return 0 if cmd in ("help", "-h", "--help") else 2


if __name__ == "__main__":
    sys.exit(main())
