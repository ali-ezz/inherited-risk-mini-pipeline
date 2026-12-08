"""Step 6: load the SBOMs into a local GUAC v1.1.0 (in-memory backend) and compare GUAC's dependency edges with the
edges our own parser (deps.py) read from the same SBOMs. Start GUAC first:  guacgql   (serves http://localhost:8080/query)
Usage: python3 scripts/guac_check.py /path/to/guacone
Only the SBOM -> dependency graph step is done in GUAC; Scorecard/OSV joins are done in Python (see README)."""
import json, subprocess, sys, re
from common import ROOT, RAW, http_json

Q = """{ IsDependency(isDependencySpec:{}){
  package{ type namespaces{ namespace names{ name versions{ version }}}}
  dependencyPackage{ type namespaces{ namespace names{ name versions{ version }}}} }}"""


def flat(p):
    ns = p["namespaces"][0]; n = ns["names"][0]
    return (p["type"], ns["namespace"], n["name"], n["versions"][0]["version"])


def sbom_edges():
    edges = set()
    for f in sorted((RAW / "sbom").glob("*.cdx.json")):
        d = json.loads(f.read_text())
        pur = lambda r: re.sub(r"\?package-id=[0-9a-f]+", "", r)
        lib = {pur(c["purl"]) for c in d["components"] if c.get("type") == "library" and c.get("purl")}
        for e in d.get("dependencies", []):
            a = pur(e["ref"])
            for b in map(pur, e.get("dependsOn", [])):
                if a in lib and b in lib:
                    edges.add((a, b))
    return edges


def purl_key(p):
    m = re.match(r"pkg:([^/]+)/(?:(.+)/)?([^/@]+)@(.+)$", p)
    from urllib.parse import unquote
    t, ns, n, v = m.groups()
    return (t, unquote(ns or ""), unquote(n), v)


def main(guacone):
    subprocess.run([guacone, "collect", "files", str(RAW / "sbom")], check=True, capture_output=True)
    res = http_json("http://localhost:8080/query", {"query": Q})
    g_all = {(flat(x["package"]), flat(x["dependencyPackage"])) for x in res["data"]["IsDependency"]}
    # GUAC also stores edges from its own "guac" pseudo-package (the SBOM root / files) to every component: ignore those
    g = {e for e in g_all if e[0][0] in ("npm", "pypi") and e[1][0] in ("npm", "pypi")}
    ours = {(purl_key(a), purl_key(b)) for a, b in sbom_edges()}
    out = {"guac_edges_all_types": len(g_all), "guac_edges_npm_pypi": len(g), "parser_edges": len(ours), "in_both": len(g & ours),
           "only_guac": len(g - ours), "only_parser": len(ours - g), "only_guac_examples": [list(map(list, e)) for e in sorted(g - ours)][:3]}
    (ROOT / "data" / "guac_check.json").write_text(json.dumps(out, indent=1))
    print(out)


if __name__ == "__main__":
    main(sys.argv[1])
