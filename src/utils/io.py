"""Shared I/O helpers: paths, polite cached HTTP, pinned git mirrors."""
from __future__ import annotations

import hashlib
import json
import subprocess
import time
from pathlib import Path
from urllib.parse import urlparse

import requests

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
MANUAL = ROOT / "data" / "manual"
PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "outputs" / "tables"
FIGURES = ROOT / "outputs" / "figures"
CACHE = RAW / "_http_cache"

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/120 Safari/537.36 (academic research; low-rate)")

# Minimum seconds between requests per host (Sports-Reference robots.txt: Crawl-delay 3)
_DELAY = {"www.baseball-reference.com": 3.5, "www.hockey-reference.com": 3.5,
          "www.basketball-reference.com": 3.5, "www.espn.com": 2.0, "en.wikipedia.org": 1.0}
# Plain research UA per host where the browser-style UA gets an empty 202 (ESPN print pages)
_UA_HOST = {"www.espn.com": "Mozilla/5.0 (academic research; low-rate)"}
_last: dict[str, float] = {}

for _p in (RAW, PROCESSED, TABLES, FIGURES, CACHE):
    _p.mkdir(parents=True, exist_ok=True)


def get(url: str, params: dict | None = None, offline: bool = False, as_json: bool = False,
        retries: int = 4, timeout: int = 60):
    """GET with an on-disk cache (data/raw/_http_cache). Cached responses are reused forever;
    delete the cache file to refresh. In offline mode a cache miss raises."""
    key = url + ("?" + json.dumps(params, sort_keys=True) if params else "")
    fn = CACHE / (hashlib.sha1(key.encode()).hexdigest() + (".json" if as_json else ".txt"))
    if fn.exists():
        txt = fn.read_text(encoding="utf-8")
        return json.loads(txt) if as_json else txt
    if offline:
        raise FileNotFoundError(f"offline and not cached: {key}")
    host = urlparse(url).netloc
    wait = _DELAY.get(host, 0.2) - (time.time() - _last.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    err = None
    for attempt in range(retries):
        try:
            r = requests.get(url, params=params, headers={"User-Agent": _UA_HOST.get(host, UA)}, timeout=timeout)
            _last[host] = time.time()
            if r.status_code == 429:
                time.sleep(30 * (attempt + 1))
                continue
            r.raise_for_status()
            if r.status_code == 202 and not r.text:
                raise requests.RequestException(f"empty 202 from {host}")
            fn.write_text(r.text, encoding="utf-8")
            return r.json() if as_json else r.text
        except requests.RequestException as e:  # retry with backoff
            err = e
            time.sleep(2 ** attempt)
    raise RuntimeError(f"GET failed after {retries} tries: {key}: {err}")


def git_mirror(url: str, commit: str, dest: Path) -> Path:
    """Clone a public git repo and check out a pinned commit (idempotent)."""
    if (dest / ".git").exists():
        head = subprocess.run(["git", "-C", str(dest), "rev-parse", "HEAD"],
                              capture_output=True, text=True).stdout.strip()
        if head.startswith(commit):
            return dest
    else:
        dest.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "-q", "--filter=blob:none", url, str(dest)], check=True)
    subprocess.run(["git", "-C", str(dest), "checkout", "-q", commit], check=True)
    return dest
