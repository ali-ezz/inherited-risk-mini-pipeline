# inherited-risk-mini-pipeline

A small, reproducible demo of the question behind the OpenSSF BEAR mentorship "Measuring Inherited Supply Chain Risk":
**do well-scored projects still depend on low-scoring or vulnerable packages?** It chains OpenSSF Scorecard, Syft
(CycloneDX SBOMs), GUAC and OSV on 10 public projects (5 npm, 5 PyPI). It is a pipeline demo on a tiny sample,
**not a finding about ecosystems**. Read [LIMITS.md](LIMITS.md) before quoting any number. Results: [REPORT.md](REPORT.md).

Run date: 2026-12-08. No new vulnerability was found or reported
(only advisories already public in OSV are used; there were none for the pinned versions).

## Tool versions
| Tool | Version | Use |
|---|---|---|
| Scorecard | v5.7.0 (Homebrew) | CLI on the 10 root repos and on 17 dependency repos the public API had no result for |
| Scorecard API | api.scorecard.dev, results dated by tool version in the raw JSON (v4.13.1 to v5.7.0) | the other 70 dependency repos |
| Syft | 1.57.2 | CycloneDX JSON, spec 1.5 (`-o cyclonedx-json@1.5`; GUAC v1.1.0 could not ingest Syft's default 1.7) |
| GUAC | v1.1.0 (`guacgql` + `guacone`, in-memory backend) | ingests the SBOMs; used to cross-check the dependency graph (see below) |
| OSV | api.osv.dev `/v1/querybatch` | known vulnerabilities per package version (osv-scanner 2.7.1 was installed but not needed) |
| Python 3.14.7 (scripts, standard library only), Node 24.21.0 / npm 12.1.0, uv 0.12.19 | | resolving dependencies |

macOS arm64. PyPI projects were installed into fresh `uv` virtualenvs (Python 3.13).

## Method in one paragraph
`scripts/sample.py` draws 5 npm + 5 PyPI projects with `random.Random(20261208)` from two fixed lists of 20 widely used
packages with GitHub repos (a convenience frame, not a random sample of the ecosystem) and pins each to its latest release on
the run date. `sbom.py` resolves **runtime** dependencies in a scratch folder and runs Syft. `deps.py` reads the SBOM graph
and computes **depth = shortest path from the project** (1 = direct), then maps each dependency to a GitHub repo through the
npm/PyPI registry record of that exact version. `score_deps.py` / `score_fallback.py` get Scorecard results; `osv_query.py`
asks OSV; `analyze.py` joins everything and writes the CSVs and `data/summary.md`; `guac_check.py` loads the SBOMs into GUAC.

Data status per dependency: `scored` / `inconclusive` (Scorecard -1) / `no_repo_mapping` / `not_analysable` (no Scorecard
result even from the CLI). OSV status: `hit` / `no_hit` ("none known", not "safe").

## Reproduce
Needs: Homebrew, Node/npm, uv, Python 3, `gh` logged in (only used to hand a token to Scorecard through the environment).
```bash
brew install scorecard syft osv-scanner
git clone https://github.com/ali-ezz/inherited-risk-mini-pipeline && cd inherited-risk-mini-pipeline
python3 scripts/sample.py          # data/sample.json   (seed 20261208; versions = latest on the day you run it)
python3 scripts/sbom.py            # data/raw/sbom/*.cdx.json
python3 scripts/deps.py            # data/deps.json
python3 scripts/osv_query.py       # data/raw/osv.json
python3 scripts/score_deps.py      # data/raw/scorecard_deps/*.json (public API)
export GITHUB_AUTH_TOKEN="$(gh auth token)"   # never write this to a file
for r in $(python3 -c "import json;print(' '.join(p['repo'] for p in json.load(open('data/sample.json'))['projects']))"); do
  mkdir -p data/raw/scorecard_roots; scorecard --repo=github.com/$r --format=json > data/raw/scorecard_roots/$(echo ${r//\//__} | tr A-Z a-z).json
done
python3 scripts/score_fallback.py  # CLI for repos the API lacks
python3 scripts/analyze.py         # data/roots.csv, data/dependencies.csv, data/summary.{json,md}
python3 -m unittest discover -s tests
```
GUAC step (optional): download `guacgql-darwin-amd64` and `guacone-darwin-amd64` from the GUAC v1.1.0 release, run `guacgql`,
then `python3 scripts/guac_check.py /path/to/guacone-darwin-amd64`.

To get the numbers in this repo exactly, use the pinned versions in `data/sample.json` rather than "latest"
(re-running later gives newer releases and different Scorecard scores).

## Files
- `data/raw/` untouched tool output (SBOMs, Scorecard JSON, OSV answers). `data/roots.csv` (per-check scores of the 10 projects), `data/dependencies.csv` (one row per project-dependency pair), `data/deps.json`, `data/summary.md|json`, `data/guac_check.json`.
- Honest note on GUAC: it was used for SBOM ingest and a graph cross-check only (its 147 npm/PyPI dependency edges equal the 147 edges our parser read). The joins to Scorecard and OSV are plain Python, not GUAC queries.
- SBOM metadata had a local scratch path; `sbom.py` replaces it with `scratch/<name>`.
