### Q1: checks with a gap (score < 5, valid scores only)

| Check | Roots (n scored) | Dependency repos (n scored) | Roots npm | Roots PyPI | Dep repos npm | Dep repos PyPI |
|---|---|---|---|---|---|---|
| CII-Best-Practices | 8/10 | 87/87 | 4/5 | 4/5 | 60/60 | 27/27 |
| Branch-Protection | 7/10 | 60/64 | 4/5 | 3/5 | 47/50 | 13/14 |
| Fuzzing | 5/10 | 73/87 | 4/5 | 1/5 | 60/60 | 13/27 |
| SAST | 7/10 | 65/87 | 4/5 | 3/5 | 43/60 | 22/27 |
| Pinned-Dependencies | 7/10 | 55/75 | 3/5 | 4/5 | 39/49 | 16/26 |
| Code-Review | 5/10 | 63/87 | 2/5 | 3/5 | 48/60 | 15/27 |
| Maintained | 4/10 | 60/87 | 3/5 | 1/5 | 50/60 | 10/27 |
| Token-Permissions | 6/10 | 41/75 | 2/5 | 4/5 | 23/49 | 18/26 |
| CI-Tests | 4/10 | 11/22 | 2/5 | 2/5 | 8/15 | 3/7 |
| Signed-Releases | 0/1 | 4/9 | 0/0 | 0/1 | 0/0 | 4/9 |
| Dependency-Update-Tool | 3/10 | 11/31 | 2/5 | 1/5 | 9/24 | 2/7 |
| Security-Policy | 2/10 | 28/87 | 1/5 | 1/5 | 15/60 | 13/27 |
| Vulnerabilities | 8/10 | 6/31 | 4/5 | 4/5 | 3/24 | 3/7 |
| License | 0/10 | 2/87 | 0/5 | 0/5 | 2/60 | 0/27 |
| Binary-Artifacts | 0/10 | 0/87 | 0/5 | 0/5 | 0/60 | 0/27 |
| Contributors | 0/10 | 0/31 | 0/5 | 0/5 | 0/24 | 0/7 |
| Dangerous-Workflow | 0/10 | 0/75 | 0/5 | 0/5 | 0/49 | 0/26 |
| Packaging | 0/3 | 0/13 | 0/2 | 0/1 | 0/3 | 0/10 |

Root scores: koa 7.6, flask 6.9, axios 6.8, celery 6.6, rich 6.4, lodash 6.1, httpx 5.8, pyyaml 4.9, dayjs 4.2, rimraf 4.1

Dependency repo score distribution (unique repos): 0-1: 1, 2-3: 29, 4-5: 30, 6-7: 25, 8-9: 2  (n=87, median 4.8)

Data status, dependency rows at depth <= 1 (root-dependency pairs, n=48): scored 48

Data status, dependency rows at depth <= 2 (root-dependency pairs, n=77): scored 77

All depths: n=98 rows; max depth 5.

### Q2: do well-scored roots depend on low-scoring or vulnerable packages?

| Root | Eco | Score | Deps d<=2 | scored | unknown* | low (<4) | OSV hits | best-case low | worst-case low |
|---|---|---|---|---|---|---|---|---|---|
| koa | npm | 7.6 | 34 | 34 | 0 | 10 | 0 | 10 | 10 |
| axios | npm | 6.8 | 10 | 10 | 0 | 6 | 0 | 6 | 6 |
| lodash | npm | 6.1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| dayjs | npm | 4.2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| rimraf | npm | 4.1 | 5 | 5 | 0 | 2 | 0 | 2 | 2 |
| flask | pypi | 6.9 | 6 | 6 | 0 | 0 | 0 | 0 | 0 |
| celery | pypi | 6.6 | 13 | 13 | 0 | 4 | 0 | 4 | 4 |
| rich | pypi | 6.4 | 3 | 3 | 0 | 1 | 0 | 1 | 1 |
| httpx | pypi | 5.8 | 6 | 6 | 0 | 0 | 0 | 0 | 0 |
| pyyaml | pypi | 4.9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

*unknown = no repo mapping, repo not analysable by the Scorecard API, or inconclusive. Best case treats unknown as fine, worst case as low.

Sensitivity (confirmed low-scoring dependency, scored deps only):

| Good root | Low dep | n good roots | with low direct dep | with low dep at depth<=2 |
|---|---|---|---|---|
| >= 5 | < 3 | 7 | 2 | 3 |
| >= 5 | < 4 | 7 | 3 | 4 |
| >= 5 | < 5 | 7 | 4 | 5 |
| >= 6 | < 3 | 6 | 2 | 3 |
| >= 6 | < 4 | 6 | 3 | 4 |
| >= 6 | < 5 | 6 | 3 | 4 |
| >= 7 | < 3 | 1 | 1 | 1 |
| >= 7 | < 4 | 1 | 1 | 1 |
| >= 7 | < 5 | 1 | 1 | 1 |

### Q3: dependency repos (depth <= 2) used by 2+ sample projects

| Repo (aggregate view) | Roots using it | Scorecard | Status |
|---|---|---|---|
| jshttp/mime-types | 2 | 6.9 | scored |
| pallets/click | 2 | 7.1 | scored |
| python/typing_extensions | 2 | 8.7 | scored |
