"""Step 4b: for repos the Scorecard API has no result for, run the Scorecard CLI (needs GITHUB_AUTH_TOKEN in the
environment: `GITHUB_AUTH_TOKEN="$(gh auth token)" python3 scripts/score_fallback.py`). The token is never printed or stored.
If the CLI also fails the repo stays 'not_analysable'."""
import json, subprocess
from concurrent.futures import ThreadPoolExecutor
from common import ROOT, RAW


def run(repo):
    out = RAW / "scorecard_deps" / (repo.replace("/", "__").lower() + ".json")
    cur = json.loads(out.read_text())
    if not cur.get("not_found"):
        return repo, "skip"
    r = subprocess.run(["scorecard", f"--repo=github.com/{repo}", "--format=json"], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
        d["source"] = "scorecard-cli"
        out.write_text(json.dumps(d, indent=1))
        return repo, d["score"]
    except Exception:
        return repo, "cli_failed: " + r.stderr[-120:].replace("\n", " ")


if __name__ == "__main__":
    repos = sorted({d["repo"] for d in json.loads((ROOT / "data" / "deps.json").read_text()) if d["repo"]}, key=str.lower)
    with ThreadPoolExecutor(4) as ex:
        for repo, res in ex.map(run, repos):
            if res != "skip": print(repo, res)
