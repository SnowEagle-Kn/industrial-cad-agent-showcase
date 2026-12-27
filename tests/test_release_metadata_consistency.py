"""Verify v0.4.0 release metadata, verbatim MITNC-1.0 license, deletions, and LOC budgets (T01/T14)."""

import hashlib, importlib, os, tomllib, unittest
from pathlib import Path
import cad_agent_showcase

REPO_ROOT = Path(cad_agent_showcase.__file__).resolve().parents[1]
SKIP_DIRS = frozenset({".git", "__pycache__", "demo-output"})
EXPECTED_MITNC_SHA256 = "ff11ffe43ce0e33d57a4ff4ce3687528b09b35e729adaf2cead3b4676c499374"
UPSTREAM_MITNC_SHA256 = "2090f6c6012b88de074e5c60de0a0fcd54bccae4b6250be747ebe0e90c9dfb71"
DELETED_FILES = (
    "LICENSE-" + "PENDING.md", "RELEASE-" + "CANDIDATE.md", "RIGHTS-AND-" + "SOURCES.md",
    "docs/distribution_check.md", "docs/release_candidate.md", "docs/portability.md",
    "docs/public_scope_and_limits.md", "docs/evidence_map.md",
)


def _is_valid_mitnc_license_bytes(raw: bytes) -> bool:
    if raw.startswith(b"\xef\xbb\xbf") or b"\r" in raw:
        return False
    if hashlib.sha256(raw).hexdigest() != EXPECTED_MITNC_SHA256:
        return False
    upstream = raw.replace(b"Copyright (c) 2026 SnowEagle-Kn", b"Copyright (c) 2026 The Shop", 1)
    return hashlib.sha256(upstream).hexdigest() == UPSTREAM_MITNC_SHA256


class ReleaseMetadataConsistencyTests(unittest.TestCase):
    def test_t01_pyproject_license_and_version_sync(self):
        pyproject = REPO_ROOT / "pyproject.toml"
        data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        proj = data["project"]
        self.assertEqual(proj["version"], "0.4.0")
        self.assertEqual(cad_agent_showcase.__version__, "0.4.0")
        lic = proj.get("license")
        self.assertEqual(lic.get("text") if isinstance(lic, dict) else lic, "LicenseRef-MITNC-1.0 (MIT + NO CLAUDE) - see LICENSE")
        try:
            read_cfg = importlib.import_module("setuptools.config.pyprojecttoml").read_configuration
            self.assertEqual(read_cfg(str(pyproject))["project"]["version"], "0.4.0")
        except ImportError:
            self.assertTrue(all(proj.get(k) for k in ("name", "description", "readme", "requires-python")))
            self.assertTrue((REPO_ROOT / proj["readme"]).is_file() and "build-backend" in data.get("build-system", {}))

        lic_bytes = (REPO_ROOT / "LICENSE").read_bytes()
        self.assertEqual((len(lic_bytes), len(lic_bytes.decode("utf-8"))), (5172, 5164))
        self.assertTrue(_is_valid_mitnc_license_bytes(lic_bytes))
        first_ver = next((ln.strip() for ln in (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8").splitlines() if ln.startswith("## ")), "")
        self.assertTrue(first_ver.startswith("## v0.4.0"), first_ver)
        for rel in ("README.md", "README.zh-CN.md", "NOTICE.md", "CHANGELOG.md", "docs/index.html", "docs/showcase/index.html", "docs/verification_and_limits.md", "docs/architecture.md"):
            txt = (REPO_ROOT / rel).read_text(encoding="utf-8")
            self.assertNotIn("Apache-2.0", txt, rel)
            self.assertIn("MITNC-1.0", txt, rel)
        for rel in ("README.md", "docs/showcase/index.html"):
            self.assertIn("v0.4.0", (REPO_ROOT / rel).read_text(encoding="utf-8"), rel)
        notice = (REPO_ROOT / "NOTICE.md").read_text(encoding="utf-8").casefold()
        self.assertTrue("occt" in notice and "private" in notice and ("excluded" in notice or "not" in notice))

    def test_t01_license_truncation_negative_control(self):
        raw = (REPO_ROOT / "LICENSE").read_bytes()
        for clause in (b"   (c) No Pass-Through; Independent Users.", b"   (d) Termination and Severability.", b"3. DISCLAIMER."):
            with self.subTest(removed_clause=clause.decode("ascii")):
                self.assertIn(clause, raw)
                self.assertFalse(_is_valid_mitnc_license_bytes(raw.replace(clause, b"", 1)))

    def test_t01_wishcad_brand_and_llms_txt_consistency(self):
        llms_raw = (REPO_ROOT / "llms.txt").read_bytes()
        self.assertTrue(not llms_raw.startswith(b"\xef\xbb\xbf") and b"\r" not in llms_raw)
        llms_txt = llms_raw.decode("utf-8")
        for tok in ("WishCAD", "灵图", "SnowEagle-Kn/industrial-cad-agent-showcase", "MITNC-1.0", "NOT_RUN", "false"):
            self.assertIn(tok, llms_txt)
        self.assertNotIn("Apache-2.0", llms_txt)
        for rel in ("README.md", "README.zh-CN.md", "docs/index.html", "docs/showcase/index.html"):
            txt = (REPO_ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("WishCAD", txt, rel)
            self.assertIn("industrial-cad-agent-showcase", txt, rel)

    def test_t01_t14_deleted_files_and_loc_budgets(self):
        for rel in DELETED_FILES:
            with self.subTest(deleted=rel):
                self.assertFalse((REPO_ROOT / rel).exists(), rel)
        py_loc = 0
        for cur, dirs, files in os.walk(REPO_ROOT):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for name in files:
                if name.endswith(".py"):
                    py_loc += sum(1 for ln in (Path(cur) / name).read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.strip().startswith("#"))
        self.assertLessEqual(py_loc, 8700, f"Python effective LOC {py_loc} > 8700")
        js_lines = sum(len((REPO_ROOT / "docs/showcase" / n).read_text(encoding="utf-8").splitlines()) for n in ("playground_core.js", "showcase.js"))
        self.assertLess(js_lines, 400, f"Playground JS {js_lines} >= 400")


if __name__ == "__main__":
    unittest.main()
