"""Step 4b: OSV lookup per package version (api.osv.dev /v1/querybatch, then /v1/vulns/<id> for severity-free id list).
Only already-public advisories are used. "no hit" means none known in OSV, not "safe"."""
import json
from common import ROOT, RAW, http_json


def purl_to_query(purl):
    return {"package": {"purl": purl}}


def main():
    deps = json.loads((ROOT / "data" / "deps.json").read_text())
    sample = json.loads((ROOT / "data" / "sample.json").read_text())["projects"]
    purls = sorted({d["purl"] for d in deps} | {f"pkg:{p['ecosystem'] if p['ecosystem']=='npm' else 'pypi'}/{p['name']}@{p['version']}" for p in sample})
    res = {}
    for i in range(0, len(purls), 100):
        chunk = purls[i:i + 100]
        out = http_json("https://api.osv.dev/v1/querybatch", {"queries": [purl_to_query(p) for p in chunk]})
        for p, r in zip(chunk, out["results"]):
            res[p] = {"status": "hit" if r.get("vulns") else "no_hit", "ids": sorted(v["id"] for v in r.get("vulns", []))}
    (RAW / "osv.json").write_text(json.dumps(res, indent=1, sort_keys=True))
    print(len(res), "purls;", sum(v["status"] == "hit" for v in res.values()), "with advisories")


if __name__ == "__main__":
    main()
