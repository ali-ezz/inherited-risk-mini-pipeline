# Do well-scored projects inherit weak links? A 10-project demo

*Run on 2026-12-08. This is a demo of a pipeline on a tiny, hand-picked sample, not a finding about npm or PyPI. Scorecard measures repository practices, not people or exploitability. See [LIMITS.md](LIMITS.md).*

**What was done.** 10 popular open source libraries (5 npm: axios, dayjs, koa, lodash, rimraf; 5 PyPI: celery, flask, httpx, pyyaml, rich), chosen with a seeded draw (seed 20261208) from two fixed lists of 20. For each, I ran Scorecard v5.7.0, built a Syft SBOM of its runtime dependencies at the latest release, mapped dependencies to GitHub repos, scored those repos with Scorecard, and asked OSV about every package version. That gave 98 project-dependency pairs (69 npm, 29 PyPI) covering 87 distinct dependency repos, down to depth 5; the questions below use depth 1 to 2 (77 pairs). Every dependency repo at depth 1 to 2 received a score, so missing data did not change any answer here (at larger scale it will).

## 1. Which checks have gaps most often, and does npm differ from PyPI?
Counting a "gap" as a score under 5 (inconclusive `-1` left out):

| Check | The 10 projects | 87 dependency repos | Dep. repos, npm (60) | Dep. repos, PyPI (27) |
|---|---|---|---|---|
| CII-Best-Practices | 8/10 | 87/87 | 60/60 | 27/27 |
| Fuzzing | 5/10 | 73/87 | 60/60 | 13/27 |
| SAST | 7/10 | 65/87 | 43/60 | 22/27 |
| Code-Review | 5/10 | 63/87 | 48/60 | 15/27 |
| Maintained | 4/10 | 60/87 | 50/60 | 10/27 |
| Token-Permissions | 6/10 | 41/75 | 23/49 | 18/26 |
| Branch-Protection | 7/10 | 60/64 | 47/50 | 13/14 |

(Denominators differ because some checks return `-1` for some repos; full table in `data/summary.md`.) The most common gaps are the "extra effort" practices: a CII badge, fuzzing, static analysis, branch protection and review. Basic hygiene checks (Binary-Artifacts, Dangerous-Workflow, Contributors) had no gaps among scored repos. Among dependency repos, npm ones show gaps more often in Fuzzing, Maintained and Code-Review, and PyPI ones in Token-Permissions and SAST. Median dependency score: npm 4.1, PyPI 5.4. Because the dependency scores come from different eras (see limits) and the frames are tiny, treat this as a pattern to test, not a result.

## 2. How often do well-scored projects depend on low-scoring or vulnerable packages?
The 10 project scores: koa 7.6, flask 6.9, axios 6.8, celery 6.6, rich 6.4, lodash 6.1, httpx 5.8, pyyaml 4.9, dayjs 4.2, rimraf 4.1 (median 6.25; only koa is 7 or more). Dependency repo scores range 1.6 to 8.7 (median 4.8); 30 of 87 are under 4 and 27 are 6 or above. So the typical dependency scores lower than the typical project in this sample.

Taking "well-scored" as 6 or more (6 projects) and "low-scoring dependency" as under 4:
- **4 of 6** have at least one low-scoring dependency at depth 1 to 2 (koa 10 of 34, axios 6 of 10, celery 4 of 13, rich 1 of 3); **3 of 6** have one directly. flask has none; lodash has no runtime dependencies at all.
- The answer moves with the cut-offs: with "low" under 3 it is 3 of 6, under 5 it is 4 of 6; with "well-scored" 5 or more it is 5 of 7 under 5 (full sensitivity table in `data/summary.md`).
- **Known vulnerabilities: none.** 0 of 104 package versions (the 10 projects plus all dependency versions) had an advisory in OSV on the run date. This is expected for newest releases and says nothing about older versions.
- Missing data: none at depth 1 to 2, so the best-case and worst-case bounds coincide.

In short: in this small sample, most well-scored projects do sit on top of dependencies with weaker practice scores, mostly small single-purpose libraries. That is a signal about where support could help, not a statement that these projects are unsafe.

## 3. Are weak dependencies shared?
Three repos are used by two or more of the 10 projects at depth 1 to 2: `jshttp/mime-types` (6.9), `pallets/click` (7.1), `python/typing_extensions` (8.7). None is low-scoring, so this sample shows **no shared weak point**. With only 10 roots, sharing is unlikely to show up; the question needs a larger sample.

## Pipeline notes
GUAC v1.1.0 ran locally (in-memory). It needed CycloneDX 1.5 SBOMs (Syft's default 1.7 was rejected). Its dependency edges between npm/PyPI packages (147) match the parser's (147) exactly; the Scorecard and OSV joins were done in Python and are labelled as such in the README. Everything finished in well under an hour of machine time.
