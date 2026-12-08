"""Step 2: resolve each pinned project's runtime dependencies in a scratch dir, then run Syft (CycloneDX JSON, spec 1.5: GUAC v1.1.0 does not ingest Syft's default 1.7).
npm: package.json with one dependency -> `npm install --package-lock-only --omit=dev` -> syft scans the lockfile.
PyPI: fresh uv venv -> `uv pip install name==version` -> syft scans the venv's site-packages.
Dev dependencies are excluded by construction (we resolve the published package, not its repo checkout)."""
import json, subprocess, shutil
from common import ROOT, RAW, WORK

(RAW / "sbom").mkdir(exist_ok=True)


def run(cmd, cwd=None):
    subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True)


def main():
    for p in json.loads((ROOT / "data" / "sample.json").read_text())["projects"]:
        key = f"{p['ecosystem']}__{p['name']}"
        out = RAW / "sbom" / f"{key}.cdx.json"
        d = WORK / key
        shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
        try:
            if p["ecosystem"] == "npm":
                (d / "package.json").write_text(json.dumps({"name": "probe", "version": "1.0.0",
                                                           "dependencies": {p["name"]: p["version"]}}))
                run(["npm", "install", "--package-lock-only", "--omit=dev", "--ignore-scripts"], d)
                target = f"dir:{d}"
            else:
                run(["uv", "venv", str(d / "venv")])
                run(["uv", "pip", "install", "--python", str(d / "venv" / "bin" / "python"), f"{p['name']}=={p['version']}"])
                target = f"dir:{next((d / 'venv' / 'lib').glob('python*/site-packages'))}"
            run(["syft", "scan", target, "-o", f"cyclonedx-json@1.5={out}", "-q"])
            sb = json.loads(out.read_text())  # drop the local scratch path from metadata before it is stored
            sb["metadata"]["component"]["name"] = f"scratch/{key}"
            out.write_text(json.dumps(sb, indent=1))
            print("ok", key)
        except subprocess.CalledProcessError as e:
            print("FAILED", key, (e.stderr or "")[-300:])


if __name__ == "__main__":
    main()
