"""Step 3: read Syft CycloneDX SBOMs -> dependency table with depth (shortest path from the root) and source repo.
Depth 1 = direct dependency of the root. Packages in the SBOM not reachable from the root get depth None.
Repo mapping comes from the npm / PyPI registry metadata of that exact name@version (GitHub URLs only)."""
import json, re
from collections import deque
from common import ROOT, RAW, npm_meta, pypi_meta

PKG_ID = re.compile(r"\?package-id=[0-9a-f]+")


def clean(ref):
    return PKG_ID.sub("", ref)


def norm(eco, name):
    return re.sub(r"[-_.]+", "-", name).lower() if eco == "pypi" else name


def parse_sbom(path, eco, root_name, root_version):
    """Return {purl: {name, version, depth}} for library components, root excluded."""
    d = json.loads(path.read_text())
    libs = {}
    for c in d["components"]:
        if c.get("type") == "library" and c.get("purl", "").startswith(f"pkg:{eco}/"):
            if eco == "npm" and c["name"] == "probe":  # our scratch package.json, not a dependency
                continue
            libs[clean(c["purl"])] = {"name": norm(eco, c["name"]), "version": c.get("version")}
    edges = {}
    for e in d.get("dependencies", []):
        edges.setdefault(clean(e["ref"]), set()).update(clean(x) for x in e.get("dependsOn", []))
    root = next((p for p, v in libs.items() if v["name"] == norm(eco, root_name) and v["version"] == root_version), None)
    depth = {root: 0} if root else {}
    q = deque([root] if root else [])
    while q:
        cur = q.popleft()
        for nxt in sorted(edges.get(cur, ())):
            if nxt in libs and nxt not in depth:
                depth[nxt] = depth[cur] + 1
                q.append(nxt)
    return {p: {**v, "depth": depth.get(p)} for p, v in libs.items() if p != root}, root is not None


def main():
    sample = json.loads((ROOT / "data" / "sample.json").read_text())["projects"]
    rows, cache = [], {}
    for p in sample:
        eco = p["ecosystem"]
        deps, found = parse_sbom(RAW / "sbom" / f"{eco}__{p['name']}.cdx.json", eco, p["name"], p["version"])
        for purl, v in sorted(deps.items()):
            k = (eco, v["name"], v["version"])
            if k not in cache:
                fn = npm_meta if eco == "npm" else pypi_meta
                cache[k] = fn(v["name"], v["version"])
            repo, status = cache[k]
            rows.append({"root": p["name"], "ecosystem": eco, "purl": purl, "name": v["name"], "version": v["version"],
                         "depth": v["depth"], "repo": repo, "repo_status": status})
        print(p["name"], "root_found_in_sbom=", found, "deps=", len(deps))
    (ROOT / "data" / "deps.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
