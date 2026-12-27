from pathlib import Path
import shutil, subprocess, unittest
from tempfile import TemporaryDirectory

import cad_agent_showcase
from cad_agent_showcase.disclosure import scan_file, scan_repository

_CAND = Path(__file__).resolve().parents[1]
ROOT = _CAND if (_CAND / "cad_agent_showcase").is_dir() else Path(cad_agent_showcase.__file__).resolve().parents[1]


class DisclosureBoundaryTests(unittest.TestCase):
    def test_public_tree(self):
        self.assertEqual(scan_repository(ROOT), [])

    @unittest.skipUnless(shutil.which("git"), "Git-index test requires a Git executable")
    def test_git_index_detects_executable_imports_in_demo_and_tools(self):
        with TemporaryDirectory() as temp:
            root, git = Path(temp), ["git", "-C", temp]
            subprocess.run(git + ["init", "--quiet", "--template="], check=True)
            (root / "README.md").write_text("OCP, OCCT, DXF and PDF boundary notes.\n", encoding="utf-8")
            (root / "literal.py").write_text("example = 'import OCP.gp'\n", encoding="utf-8")
            subprocess.run(git + ["add", "--", "README.md", "literal.py"], check=True)
            self.assertEqual(scan_repository(root), [])
            for directory, code in (("demo", "import io, OCP.gp\n"), ("tools", "from PyMuPDF import open\n")):
                with self.subTest(directory=directory):
                    name = f"{directory}/sample.py"
                    path = root / name; path.parent.mkdir(); path.write_text(code, encoding="utf-8")
                    self.assertEqual(scan_repository(root), [])
                    subprocess.run(git + ["add", "--", name], check=True)
                    self.assertEqual(scan_repository(root), [f"{name}:1: prohibited CAD/media import"])
                    subprocess.run(git + ["rm", "--quiet", "--cached", "--", name], check=True)

    def test_source_archive_also_checks_code_and_private_paths(self):
        with TemporaryDirectory() as temp:
            root = Path(temp); (root / "examples").mkdir()
            (root / "examples/probe.py").write_text("from PIL import Image\n", encoding="utf-8")
            host_path = chr(67) + ":/" + "Users" + "/sample/"
            (root / "README.md").write_text(f"Illustrative test fixture {host_path}\n", encoding="utf-8")
            self.assertEqual(scan_repository(root), ["README.md: private host path", "examples/probe.py:1: prohibited CAD/media import"])

    def test_exact_restricted_name_uses_the_reviewer_inventory(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text("See prototype_core.py.\n", encoding="utf-8")
            self.assertEqual(scan_repository(root), [])
            self.assertEqual(scan_repository(root, private_filenames={"prototype_core.py"}), ["README.md: restricted source filename"])

    def test_email_exact_domain_matrix_27_cases(self):
        bad = ("a@" + "163" + ".com", "a@" + "real" + ".io", "a@" + "corp" + ".dev", "a@" + "corp.co" + ".uk",
               "a@" + "example.com" + ".cn", "a@" + "users.noreply.github.com" + ".cn", "a@" + "local" + ".invalid")
        ok = ("a@" + "example.com", "SnowEagle-Kn@" + "users.noreply.github.com")
        fmts = ("{e}\n", "Contact {e}.\n", "Contact {e}. Next sentence.\n")
        with TemporaryDirectory() as temp:
            sample = Path(temp) / "note.md"
            for email, exp in [(e, ["note.md: disallowed email address"]) for e in bad] + [(e, []) for e in ok]:
                for fmt in fmts:
                    with self.subTest(email=email, fmt=fmt.strip()):
                        sample.write_text(fmt.format(e=email), encoding="utf-8")
                        self.assertEqual(scan_file(sample), exp)

    def test_redlines_jargon_and_k01_k05_allowlist(self):
        self.assertEqual(scan_file(ROOT / "cad_agent_showcase" / "disclosure.py"), [])
        flagged = (
            ("note.md", "executing developer: " + "Cod" + "ex\n", "disallowed attribution marker"),
            ("note.md", "Cod" + "ex <bot@example.com>\n", "disallowed attribution marker"),
            ("note.md", "Prepared with " + "Cod" + "ex development agent\n", "disallowed attribution marker"),
            ("note.md", "CAD-" + "PUBLIC-CLOSEOUT\n", "internal governance jargon"),
            ("note.md", "Gate " + "B" + "3 check\n", "internal governance jargon"),
            ("note.md", "Check " + "U0" + "9 item\n", "internal governance jargon"),
            ("note.md", "flag: public_" + "release_ready\n", "internal governance jargon"),
            ("note.md", "status: pending_" + "local\n", "internal governance jargon"),
            ("note.md", "status: pending_" + "remote\n", "internal governance jargon"),
            ("note.md", "LICENSE-" + "PENDING\n", "internal governance jargon"),
            ("note.md", "Run Shadow" + "Sim\n", "internal governance jargon"),
            ("note.md", "Rule F0" + "37\n", "internal governance jargon"),
            ("note.md", "See \u6a21\u578b.py\n", "restricted source filename"),
            ("probe.py", "import " + "shapely\n", "prohibited CAD/media import"),
        )
        with TemporaryDirectory() as temp:
            root = Path(temp)
            for fname, text, expected in flagged:
                with self.subTest(expected=expected, sample=text.strip()):
                    p = root / fname; p.write_text(text, encoding="utf-8")
                    self.assertTrue(any(expected in f for f in scan_file(p)))
            ok = root / "aliases.md"
            ok.write_text("Public aliases K01, K02, K03, K04, and K05 are allowed.\n", encoding="utf-8")
            self.assertEqual(scan_file(ok), [])
