"""Shared helpers: paths, cached HTTP JSON, repo-URL normalisation."""
import json, re, time, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
WORK = ROOT / "work"  # scratch (lockfiles, venvs); git-ignored, not published
for p in (RAW, WORK):
    p.mkdir(parents=True, exist_ok=True)

UA = "inherited-risk-mini-pipeline/0.1 (research demo)"


def http_json(url, data=None, retries=3):
    """GET (or POST json) -> parsed JSON, or None on 404. Retries on transient errors."""
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, headers={"User-Agent": UA, "Content-Type": "application/json"})
    for i in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (404, 400):
                return None
            time.sleep(2 * (i + 1))
        except Exception:
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"failed: {url}")


_GH = re.compile(r"github\.com[/:]([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?(?:[/#?].*)?$")


def github_repo(url):
    """Return 'owner/repo' if url points at GitHub, else None."""
    if not url:
        return None
    m = _GH.search(url.strip())
    return f"{m.group(1)}/{m.group(2)}" if m else None  # keep case: the Scorecard API is case-sensitive


def npm_meta(name, version):
    """(repo, status) for an npm package version using the registry."""
    d = http_json(f"https://registry.npmjs.org/{name.replace('/', '%2F')}/{version}")
    if d is None:
        return None, "registry_not_found"
    r = d.get("repository")
    url = r.get("url") if isinstance(r, dict) else r
    repo = github_repo(url) or github_repo(d.get("homepage"))
    return repo, ("ok" if repo else "no_github_repo")


def pypi_meta(name, version):
    d = http_json(f"https://pypi.org/pypi/{name}/{version}/json")
    if d is None:
        return None, "registry_not_found"
    info = d["info"]
    urls = list((info.get("project_urls") or {}).values()) + [info.get("home_page")]
    for u in urls:
        repo = github_repo(u)
        if repo:
            return repo, "ok"
    return None, "no_github_repo"
