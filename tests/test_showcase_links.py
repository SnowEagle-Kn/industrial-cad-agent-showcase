"""Verify showcase HTML links, CSP safety, and dual-environment (.git / archive) parity."""

from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import unquote, urlparse

REPO_ROOT = Path(__file__).resolve().parents[1]
BLOB_MAIN_PREFIX = "https://github.com/SnowEagle-Kn/industrial-cad-agent-showcase/blob/main/"
REPO_HOME_URL = "https://github.com/SnowEagle-Kn/industrial-cad-agent-showcase"
REPO_ALLOWED_TOP_PATHS = {
    REPO_HOME_URL,
    f"{REPO_HOME_URL}/actions",
    f"{REPO_HOME_URL}/releases",
}


class _ShowcaseParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.csp_headers: list[str] = []
        self.external_assets: list[tuple[str, str]] = []
        self.img_srcs: list[str] = []
        self.anchor_hrefs: list[str] = []
        self.zoom_targets: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if tag == "meta":
            equiv = (attr_map.get("http-equiv") or "").strip().lower()
            if equiv == "content-security-policy":
                self.csp_headers.append(attr_map.get("content") or "")
        elif tag in ("script", "link"):
            url = attr_map.get("src") or attr_map.get("href")
            if url:
                self.external_assets.append((tag, url))
        elif tag == "img":
            src = attr_map.get("src")
            if src:
                self.img_srcs.append(src)
                if src.startswith(("http://", "https://", "//")):
                    self.external_assets.append((tag, src))
        elif tag == "a":
            href = attr_map.get("href")
            if href:
                self.anchor_hrefs.append(href)
        zoom = attr_map.get("data-zoom-target")
        if zoom:
            self.zoom_targets.append(zoom)


def _validate_csp_header(csp: str) -> list[str]:
    """Verify strict default-src 'none' CSP using directive parsing (not substring checks)."""
    errors: list[str] = []
    directives = [part.strip() for part in csp.split(";") if part.strip()]
    parsed: dict[str, list[str]] = {}
    for raw in directives:
        tokens = raw.split()
        name = tokens[0].lower()
        values = [tok.lower() for tok in tokens[1:]]
        if name in parsed:
            errors.append(f"Duplicate CSP directive '{name}': {csp!r}")
        else:
            parsed[name] = values
        for tok in values:
            if "*" in tok or tok.startswith(("http:", "https:")):
                errors.append(f"Unsafe network/wildcard CSP token '{tok}' in {name}: {csp!r}")
    if parsed.get("default-src") != ["'none'"]:
        errors.append(f"CSP default-src must be strictly 'none': {csp!r}")
    return errors


def validate_showcase_tree(repo_root: Path) -> list[str]:
    """Validate docs/showcase/index.html using only the on-disk file tree (no .git needed)."""
    errors: list[str] = []
    repo_root = repo_root.resolve()
    docs_root = (repo_root / "docs").resolve()
    showcase_html = docs_root / "showcase" / "index.html"
    if not showcase_html.is_file():
        return [f"Missing showcase HTML: {showcase_html}"]

    parser = _ShowcaseParser()
    parser.feed(showcase_html.read_text(encoding="utf-8"))

    if not parser.csp_headers:
        errors.append("Missing Content-Security-Policy meta tag")
    else:
        for csp in parser.csp_headers:
            errors.extend(_validate_csp_header(csp))

    if parser.external_assets:
        errors.append(f"External script/link/img assets forbidden under strict CSP: {parser.external_assets!r}")

    showcase_dir = showcase_html.parent
    for ref in parser.img_srcs + parser.zoom_targets:
        if ref.startswith(("http://", "https://", "//", "data:")):
            errors.append(f"Non-local showcase image target: {ref}")
            continue
        resolved = (showcase_dir / unquote(ref)).resolve()
        if not resolved.is_relative_to(docs_root):
            errors.append(f"Image reference escapes docs/: {ref}")
        elif not resolved.is_file():
            errors.append(f"Missing or non-file image asset: {ref}")

    for href in parser.anchor_hrefs:
        if href.startswith("#"):
            continue
        if href.startswith(("http://", "https://")):
            if href.startswith(BLOB_MAIN_PREFIX):
                rel = unquote(href[len(BLOB_MAIN_PREFIX):]).split("#", 1)[0].rstrip("/")
                target = (repo_root / rel).resolve()
                if not rel or not target.is_relative_to(repo_root) or not target.is_file():
                    errors.append(f"Missing blob/main file target on disk: {rel or href}")
            elif href not in REPO_ALLOWED_TOP_PATHS and not href.startswith(f"{REPO_HOME_URL}/releases/"):
                errors.append(f"Unexpected external URL in showcase HTML: {href}")
            continue
        if href.startswith("//") or urlparse(href).scheme:
            errors.append(f"Unsupported URL scheme in showcase HTML: {href}")
            continue
        rel_part = unquote(href.split("#", 1)[0])
        resolved = (showcase_dir / rel_part).resolve()
        if not resolved.is_relative_to(docs_root):
            errors.append(f"Relative link escapes docs/ (breaks GitHub Pages /docs): {href}")
        elif not resolved.is_file():
            errors.append(f"Missing or non-file docs-relative target: {href}")

    return errors


class ShowcaseLinksTests(unittest.TestCase):
    def test_real_showcase_html_links_and_csp(self) -> None:
        errors = validate_showcase_tree(REPO_ROOT)
        self.assertEqual(errors, [], f"Showcase link/CSP violations: {errors}")

    def test_git_and_archive_snapshot_parity_positive_and_negative(self) -> None:
        sample_ok = """<!doctype html><html><head>
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
</head><body>
<img src="media/sample.png" alt="ok">
<a href="MEDIA.md">Media</a>
<a href="https://github.com/SnowEagle-Kn/industrial-cad-agent-showcase/blob/main/README.md">Present</a>
</body></html>"""
        sample_bad_link = sample_ok.replace("blob/main/README.md", "blob/main/does/not/exist.py")
        sample_bad_csp = sample_ok.replace("default-src 'none'", "default-src *; report-to default-src 'none'")
        sample_dir_img = sample_ok.replace("media/sample.png", "media")

        for with_git in (True, False):
            with self.subTest(with_git=with_git):
                with TemporaryDirectory(prefix="showcase-link-parity-") as tmp:
                    root = Path(tmp)
                    if with_git:
                        (root / ".git").mkdir()
                        (root / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
                    (root / "README.md").write_text("# Sample\n", encoding="utf-8")
                    (root / "docs" / "showcase" / "media").mkdir(parents=True)
                    (root / "docs" / "showcase" / "MEDIA.md").write_text("# Media\n", encoding="utf-8")
                    (root / "docs" / "showcase" / "media" / "sample.png").write_bytes(b"\x89PNG\r\n\x1a\n")
                    html_path = root / "docs" / "showcase" / "index.html"

                    html_path.write_text(sample_ok, encoding="utf-8")
                    self.assertEqual(validate_showcase_tree(root), [])

                    html_path.write_text(sample_bad_link, encoding="utf-8")
                    bad_errors = validate_showcase_tree(root)
                    self.assertEqual(len(bad_errors), 1)
                    self.assertIn("does/not/exist.py", bad_errors[0])

                    html_path.write_text(sample_bad_csp, encoding="utf-8")
                    csp_errors = validate_showcase_tree(root)
                    self.assertTrue(any("default-src" in e or "Wildcard" in e or "Unsafe" in e for e in csp_errors), csp_errors)

                    html_path.write_text(sample_dir_img, encoding="utf-8")
                    dir_errors = validate_showcase_tree(root)
                    self.assertEqual(len(dir_errors), 1)
                    self.assertIn("non-file image asset", dir_errors[0])


if __name__ == "__main__":
    unittest.main()
