"""Light offline tests: python3 -m unittest discover -s tests"""
import sys, unittest, json, tempfile, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
from common import github_repo
from deps import parse_sbom, clean
from analyze import classify


class T(unittest.TestCase):
    def test_github_repo(self):
        self.assertEqual(github_repo("git+https://github.com/Foo/Bar.git"), "Foo/Bar")
        self.assertEqual(github_repo("https://github.com/foo/bar/tree/main/pkg"), "foo/bar")
        self.assertIsNone(github_repo("https://gitlab.com/foo/bar"))
        self.assertIsNone(github_repo(None))

    def test_clean(self):
        self.assertEqual(clean("pkg:npm/a@1?package-id=abc123"), "pkg:npm/a@1")

    def test_depth_is_shortest_path(self):
        comp = lambda n: {"type": "library", "name": n, "version": "1", "purl": f"pkg:npm/{n}@1?package-id=aa"}
        sbom = {"components": [comp(n) for n in "rabc"],
                "dependencies": [{"ref": "pkg:npm/r@1?package-id=aa", "dependsOn": ["pkg:npm/a@1?package-id=aa", "pkg:npm/c@1?package-id=aa"]},
                                 {"ref": "pkg:npm/a@1?package-id=aa", "dependsOn": ["pkg:npm/b@1?package-id=aa", "pkg:npm/c@1?package-id=aa"]}]}
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(sbom, f)
        deps, found = parse_sbom(pathlib.Path(f.name), "npm", "r", "1")
        self.assertTrue(found)
        self.assertEqual({v["name"]: v["depth"] for v in deps.values()}, {"a": 1, "b": 2, "c": 1})

    def test_status_model(self):
        self.assertEqual(classify(None, None)[0], "no_repo_mapping")
        self.assertEqual(classify(None, "a/b")[0], "not_analysable")
        self.assertEqual(classify({"score": -1, "checks": []}, "a/b")[0], "inconclusive")
        self.assertEqual(classify({"score": 5.5, "checks": [{"name": "X", "score": 3}]}, "a/b"), ("scored", 5.5, {"X": 3}))


if __name__ == "__main__":
    unittest.main()
