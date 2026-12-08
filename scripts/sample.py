"""Step 1: seeded sample. 5 npm + 5 PyPI from fixed candidate lists; pin to latest release at run time."""
import json, random, sys
from common import ROOT, http_json, github_repo

SEED = 20261208  # date of the run, YYYYMMDD
# Rule: fixed, hand-written lists of 20 widely used packages per ecosystem that have a GitHub repo
# (a convenience frame, NOT a random sample of the ecosystem). 5 are drawn from each with random.Random(SEED).
NPM = "express lodash axios react chalk commander debug yargs moment uuid dayjs fastify koa mocha minimist semver async glob rimraf bluebird".split()
PYPI = "flask requests django click numpy pandas jinja2 pytest urllib3 pyyaml sqlalchemy fastapi httpx rich attrs boto3 pydantic scrapy celery black".split()


def latest(eco, name):
    if eco == "npm":
        d = http_json(f"https://registry.npmjs.org/{name}/latest")
        r = d.get("repository"); url = r.get("url") if isinstance(r, dict) else r
        return d["version"], github_repo(url)
    d = http_json(f"https://pypi.org/pypi/{name}/json")
    urls = list((d["info"].get("project_urls") or {}).values())
    repo = next((github_repo(u) for u in urls if github_repo(u)), None)
    return d["info"]["version"], repo


def main():
    rng = random.Random(SEED)
    out = []
    for eco, frame in (("npm", NPM), ("pypi", PYPI)):
        for name in sorted(rng.sample(sorted(frame), 5)):
            v, repo = latest(eco, name)
            out.append({"ecosystem": eco, "name": name, "version": v, "repo": repo})
    (ROOT / "data" / "sample.json").write_text(json.dumps({"seed": SEED, "projects": out}, indent=1))
    for o in out: print(o)


if __name__ == "__main__":
    main()
