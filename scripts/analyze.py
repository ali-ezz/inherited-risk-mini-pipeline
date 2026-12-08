"""Step 5: join everything, write tidy CSVs and data/summary.json + data/summary.md (tables used in REPORT.md).
Thresholds are arbitrary and shown with sensitivity: GOOD root >= 6 (also 5, 7); LOW dependency < 4 (also 3, 5);
a check "gap" = score 0-4 (valid scores only; -1 is inconclusive and excluded)."""
import csv, json, statistics as st
from collections import Counter, defaultdict
from common import ROOT, RAW

GOOD, LOW, GAP = 6, 4, 5  # root>=GOOD is good; dep score<LOW is low; check score<GAP is a gap


def load_sc(path):
    if not path.exists() or path.stat().st_size == 0:
        return None
    d = json.loads(path.read_text())
    return None if d.get("not_found") else d


def classify(sc, repo):
    """status, score, checks -- the four-way data-status model."""
    if repo is None:
        return "no_repo_mapping", None, {}
    if sc is None:
        return "not_analysable", None, {}
    if sc["score"] < 0:
        return "inconclusive", None, {}
    return "scored", sc["score"], {c["name"]: c["score"] for c in sc["checks"]}


def pct(n, d):
    return f"{n}/{d} ({100*n/d:.0f}%)" if d else "n/a"


def main():
    sample = json.loads((ROOT / "data" / "sample.json").read_text())["projects"]
    deps = json.loads((ROOT / "data" / "deps.json").read_text())
    osv = json.loads((RAW / "osv.json").read_text())
    roots = []
    for p in sample:
        sc = load_sc(RAW / "scorecard_roots" / (p["repo"].replace("/", "__").lower() + ".json"))
        status, score, checks = classify(sc, p["repo"])
        purl = f"pkg:{p['ecosystem']}/{p['name']}@{p['version']}"
        roots.append({**p, "status": status, "score": score, "checks": checks, "osv": osv.get(purl, {}).get("ids", []),
                      "scorecard_date": sc.get("date") if sc else None})
    rows = []
    for d in deps:
        sc = load_sc(RAW / "scorecard_deps" / ((d["repo"] or "").replace("/", "__").lower() + ".json")) if d["repo"] else None
        status, score, checks = classify(sc, d["repo"])
        rows.append({**d, "status": status, "score": score, "checks": checks, "osv": osv.get(d["purl"], {}).get("ids", [])})

    # ---- tidy CSVs
    with open(ROOT / "data" / "roots.csv", "w", newline="") as f:
        names = sorted({n for r in roots for n in r["checks"]})
        w = csv.writer(f); w.writerow(["ecosystem", "name", "version", "repo", "status", "score", "osv_advisories"] + names)
        for r in roots:
            w.writerow([r["ecosystem"], r["name"], r["version"], r["repo"], r["status"], r["score"], len(r["osv"])] + [r["checks"].get(n, "") for n in names])
    with open(ROOT / "data" / "dependencies.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["root", "ecosystem", "purl", "depth", "repo", "status", "scorecard_score", "osv_advisories"])
        for r in rows:
            w.writerow([r["root"], r["ecosystem"], r["purl"], r["depth"], r["repo"] or "", r["status"], r["score"] if r["score"] is not None else "", len(r["osv"])])

    S, md = {}, []
    # ---- Q1 failing checks
    def gaps(items):
        c, n = Counter(), Counter()
        for it in items:
            for k, v in it["checks"].items():
                if v >= 0:
                    n[k] += 1; c[k] += v < GAP
        return c, n
    uniq = {}
    for r in rows:
        if r["status"] == "scored": uniq[r["repo"].lower()] = r  # package-level: one entry per repo
    for label, items in (("roots npm", [r for r in roots if r["ecosystem"] == "npm"]), ("roots pypi", [r for r in roots if r["ecosystem"] == "pypi"]),
                         ("dep repos npm", [r for r in uniq.values() if r["ecosystem"] == "npm"]), ("dep repos pypi", [r for r in uniq.values() if r["ecosystem"] == "pypi"])):
        c, n = gaps(items)
        S[f"gaps_{label}"] = {k: [c[k], n[k]] for k in sorted(n)}
    allroots_c, allroots_n = gaps(roots)
    alldeps_c, alldeps_n = gaps(list(uniq.values()))
    md.append(f"### Q1: checks with a gap (score < {GAP}, valid scores only)\n\n| Check | Roots (n scored) | Dependency repos (n scored) | Roots npm | Roots PyPI | Dep repos npm | Dep repos PyPI |\n|---|---|---|---|---|---|---|")
    for k in sorted(alldeps_n, key=lambda k: -(alldeps_c[k] / alldeps_n[k])):
        cell = lambda key: (lambda a: f"{a[0]}/{a[1]}")(S[key].get(k, [0, 0]))
        md.append(f"| {k} | {allroots_c[k]}/{allroots_n[k]} | {alldeps_c[k]}/{alldeps_n[k]} | {cell('gaps_roots npm')} | {cell('gaps_roots pypi')} | {cell('gaps_dep repos npm')} | {cell('gaps_dep repos pypi')} |")
    md.append("\nRoot scores: " + ", ".join(f"{r['name']} {r['score']}" for r in sorted(roots, key=lambda r: -(r['score'] or -1))))
    dscores = sorted(r["score"] for r in uniq.values())
    S["dep_repo_score_summary"] = {"n": len(dscores), "median": st.median(dscores), "min": dscores[0], "max": dscores[-1]}
    bins = Counter(int(s) // 2 * 2 for s in dscores)
    md.append("\nDependency repo score distribution (unique repos): " + ", ".join(f"{b}-{b+1}: {bins[b]}" for b in range(0, 10, 2)) + f"  (n={len(dscores)}, median {st.median(dscores):.1f})")

    # ---- data status
    for depth_lim in (1, 2):
        sub = [r for r in rows if r["depth"] is not None and r["depth"] <= depth_lim]
        S[f"status_depth<={depth_lim}"] = dict(Counter(r["status"] for r in sub))
        md.append(f"\nData status, dependency rows at depth <= {depth_lim} (root-dependency pairs, n={len(sub)}): " + ", ".join(f"{k} {v}" for k, v in sorted(Counter(r['status'] for r in sub).items())))
    sub = [r for r in rows if r["depth"] is not None]
    md.append(f"\nAll depths: n={len(sub)} rows; max depth {max(r['depth'] for r in sub)}.")

    # ---- Q2
    md.append(f"\n### Q2: do well-scored roots depend on low-scoring or vulnerable packages?\n")
    md.append("| Root | Eco | Score | Deps d<=2 | scored | unknown* | low (<%d) | OSV hits | best-case low | worst-case low |\n|---|---|---|---|---|---|---|---|---|---|" % LOW)
    q2 = {}
    for r in sorted(roots, key=lambda r: (r["ecosystem"], -(r["score"] or -1))):
        ds = [x for x in rows if x["root"] == r["name"] and x["depth"] is not None and x["depth"] <= 2]
        sc_ = [x for x in ds if x["status"] == "scored"]
        low = [x for x in sc_ if x["score"] < LOW]
        unk = [x for x in ds if x["status"] != "scored"]
        hits = [x for x in ds if x["osv"]]
        q2[r["name"]] = {"n": len(ds), "scored": len(sc_), "unknown": len(unk), "low": len(low), "low_names": sorted({x["name"] for x in low}), "osv_hits": len(hits)}
        md.append(f"| {r['name']} | {r['ecosystem']} | {r['score']} | {len(ds)} | {len(sc_)} | {len(unk)} | {len(low)} | {len(hits)} | {len(low)} | {len(low)+len(unk)} |")
    md.append("\n*unknown = no repo mapping, repo not analysable by the Scorecard API, or inconclusive. Best case treats unknown as fine, worst case as low.")
    S["q2"] = q2
    sens = []
    for g in (5, 6, 7):
        goods = [r for r in roots if r["score"] is not None and r["score"] >= g]
        for l in (3, 4, 5):
            n_low = sum(1 for r in goods if any(x["status"] == "scored" and x["score"] < l for x in rows if x["root"] == r["name"] and x["depth"] is not None and x["depth"] <= 2))
            n_dir = sum(1 for r in goods if any(x["status"] == "scored" and x["score"] < l for x in rows if x["root"] == r["name"] and x["depth"] == 1))
            sens.append(f"| >= {g} | < {l} | {len(goods)} | {n_dir} | {n_low} |")
    md.append("\nSensitivity (confirmed low-scoring dependency, scored deps only):\n\n| Good root | Low dep | n good roots | with low direct dep | with low dep at depth<=2 |\n|---|---|---|---|---|\n" + "\n".join(sens))
    S["roots_with_osv_hit_any_depth"] = sorted({x["root"] for x in rows if x["osv"]} | {r["name"] for r in roots if r["osv"]})
    S["osv_hits_total_packages"] = sum(1 for x in rows if x["osv"])

    # ---- Q3
    by_repo = defaultdict(set)
    for x in rows:
        if x["repo"] and x["depth"] is not None and x["depth"] <= 2: by_repo[x["repo"].lower()].add(x["root"])
    shared = {k: sorted(v) for k, v in by_repo.items() if len(v) >= 2}
    byr = {x["repo"].lower(): x for x in rows if x["repo"]}
    md.append("\n### Q3: dependency repos (depth <= 2) used by 2+ sample projects\n\n| Repo (aggregate view) | Roots using it | Scorecard | Status |\n|---|---|---|---|")
    for k, v in sorted(shared.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        x = byr[k]; md.append(f"| {k} | {len(v)} | {x['score']} | {x['status']} |")
    S["shared"] = shared
    (ROOT / "data" / "summary.json").write_text(json.dumps(S, indent=1))
    (ROOT / "data" / "summary.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
