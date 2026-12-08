"""Step 4a: Scorecard for dependency repos (all depths), via the public Scorecard API (api.scorecard.dev),
which serves results produced by the same Scorecard tool. Roots are run with the CLI instead (see README).
Status per repo: scored | inconclusive (aggregate -1) | not_analysable (API has no result)."""
import json
from common import ROOT, RAW, http_json

(RAW / "scorecard_deps").mkdir(exist_ok=True)


def main():
    repos = sorted({r["repo"] for r in json.loads((ROOT / "data" / "deps.json").read_text()) if r["repo"]}, key=str.lower)
    for repo in repos:
        out = RAW / "scorecard_deps" / (repo.replace("/", "__").lower() + ".json")
        if out.exists():
            continue
        d = http_json(f"https://api.scorecard.dev/projects/github.com/{repo}")
        out.write_text(json.dumps(d if d is not None else {"not_found": True}, indent=1))
        print(repo, d and d.get("score"))


if __name__ == "__main__":
    main()
