"""Verify docs/index.html and docs/showcase/index.html links, strict CSP, and archive parity (T10)."""

from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import unquote, urlparse
import cad_agent_showcase

_CAND = Path(__file__).resolve().parents[1]
REPO_ROOT = _CAND if (_CAND / "docs").is_dir() else Path(cad_agent_showcase.__file__).resolve().parents[1]
BLOB_MAIN_PREFIX = "https://github.com/SnowEagle-Kn/industrial-cad-agent-showcase/blob/main/"
REPO_HOME_URL = "https://github.com/SnowEagle-Kn/industrial-cad-agent-showcase"
REPO_ALLOWED_TOP_PATHS = {REPO_HOME_URL, f"{REPO_HOME_URL}/actions", f"{REPO_HOME_URL}/releases"}


class _ShowcaseParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.csp_headers, self.external_assets, self.scripts = [], [], []
        self.inline_handlers, self.js_urls, self.img_srcs, self.anchor_hrefs, self.zoom_targets = [], [], [], [], []
        self._cur: dict[str, str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        am = {k.lower(): v for k, v in attrs}
        for k, v in am.items():
            if k.startswith("on"): self.inline_handlers.append((tag, k))
            if v and v.strip().lower().startswith("javascript:"): self.js_urls.append((tag, k, v))
        if tag == "meta" and (am.get("http-equiv") or "").strip().lower() == "content-security-policy":
            self.csp_headers.append(am.get("content") or "")
        elif tag == "script":
            self._cur = {"src": am.get("src") or "", "type": (am.get("type") or "").strip().lower(), "body": ""}
            self.scripts.append(self._cur)
            if self._cur["src"].startswith(("http://", "https://", "//")): self.external_assets.append((tag, self._cur["src"]))
        elif tag == "link" and am.get("href"): self.external_assets.append((tag, am["href"] or ""))
        elif tag == "img" and am.get("src"):
            src = am["src"] or ""; self.img_srcs.append(src)
            if src.startswith(("http://", "https://", "//")): self.external_assets.append((tag, src))
        elif tag == "a" and am.get("href"): self.anchor_hrefs.append(am["href"] or "")
        if am.get("data-zoom-target"): self.zoom_targets.append(am["data-zoom-target"] or "")

    def handle_data(self, data: str) -> None:
        if self._cur is not None: self._cur["body"] += data

    def handle_endtag(self, tag: str) -> None:
        if tag == "script": self._cur = None


def _validate_csp(csp: str, allow_self_script: bool, label: str) -> list[str]:
    errors, parsed = [], {}
    for raw in (p.strip() for p in csp.split(";") if p.strip()):
        toks = raw.split(); name, vals = toks[0].lower(), [t.lower() for t in toks[1:]]
        errors.append(f"{label}: duplicate CSP '{name}'") if name in parsed else parsed.__setitem__(name, vals)
        errors.extend(f"{label}: unsafe CSP token '{t}' in {name}" for t in vals if "*" in t or t.startswith(("http:", "https:")))
    if parsed.get("default-src") != ["'none'"]: errors.append(f"{label}: CSP default-src must be 'none'")
    if allow_self_script and parsed.get("script-src") != ["'self'"]:
        errors.append(f"{label}: CSP script-src must be strictly 'self'")
    elif not allow_self_script and "script-src" in parsed and parsed["script-src"] != ["'none'"]:
        errors.append(f"{label}: root page must not relax script-src")
    return errors


def _validate_page(repo_root: Path, docs_root: Path, html_path: Path, allow_self_script: bool) -> list[str]:
    label = html_path.relative_to(repo_root).as_posix()
    if not html_path.is_file(): return [f"Missing HTML page: {label}"]
    p = _ShowcaseParser(); p.feed(html_path.read_text(encoding="utf-8"))
    errs = [] if p.csp_headers else [f"{label}: missing Content-Security-Policy"]
    for csp in p.csp_headers: errs.extend(_validate_csp(csp, allow_self_script, label))
    if p.external_assets: errs.append(f"{label}: external assets forbidden: {p.external_assets!r}")
    if p.inline_handlers: errs.append(f"{label}: inline on* handlers forbidden: {p.inline_handlers!r}")
    if p.js_urls: errs.append(f"{label}: javascript: URLs forbidden: {p.js_urls!r}")
    page_dir = html_path.parent
    if not allow_self_script:
        if p.scripts: errs.append(f"{label}: <script> tags forbidden on zero-script root page")
    else:
        for sc in p.scripts:
            if sc["body"].strip(): errs.append(f"{label}: inline <script> body forbidden")
            if sc["type"] == "module": errs.append(f"{label}: type='module' script forbidden")
            src = sc["src"]
            if not src or src.startswith(("http://", "https://", "//", "data:", "javascript:")) or not src.endswith(".js"):
                errs.append(f"{label}: invalid script src: {src!r}")
            else:
                res = (page_dir / unquote(src)).resolve()
                if not res.is_relative_to(docs_root) or not res.is_file(): errs.append(f"{label}: missing script: {src}")
    for ref in p.img_srcs + p.zoom_targets:
        if ref.startswith(("http://", "https://", "//", "data:")): errs.append(f"{label}: non-local image: {ref}"); continue
        res = (page_dir / unquote(ref)).resolve()
        if not res.is_relative_to(docs_root) or not res.is_file(): errs.append(f"{label}: missing or non-file image asset: {ref}")
    for href in p.anchor_hrefs:
        if href.startswith("#") or href.strip().lower().startswith("javascript:"): continue
        if href.startswith(("http://", "https://")):
            if href.startswith(BLOB_MAIN_PREFIX):
                rel = unquote(href[len(BLOB_MAIN_PREFIX):]).split("#", 1)[0].rstrip("/")
                tgt = (repo_root / rel).resolve()
                if not rel or not tgt.is_relative_to(repo_root) or not tgt.is_file(): errs.append(f"{label}: missing blob/main target: {rel or href}")
            elif href not in REPO_ALLOWED_TOP_PATHS and not href.startswith(f"{REPO_HOME_URL}/releases/"):
                errs.append(f"{label}: unexpected external URL: {href}")
            continue
        if href.startswith("//") or urlparse(href).scheme: errs.append(f"{label}: unsupported URL scheme: {href}"); continue
        res = (page_dir / unquote(href.split("#", 1)[0])).resolve()
        if not res.is_relative_to(docs_root) or not res.is_file(): errs.append(f"{label}: missing relative link: {href}")
    return errs


def validate_showcase_tree(repo_root: Path) -> list[str]:
    """Validate docs/index.html and docs/showcase/index.html using only on-disk files."""
    rr = repo_root.resolve(); dr = (rr / "docs").resolve()
    return _validate_page(rr, dr, dr / "index.html", False) + _validate_page(rr, dr, dr / "showcase/index.html", True)


class ShowcaseLinksTests(unittest.TestCase):
    def test_real_showcase_html_links_and_csp(self) -> None:
        errors = validate_showcase_tree(REPO_ROOT)
        self.assertEqual(errors, [], f"Showcase link/CSP violations: {errors}")

    def test_git_and_archive_snapshot_parity_positive_and_negative(self) -> None:
        r_ok = '<!doctype html><html><head><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; img-src \'self\' data:; style-src \'unsafe-inline\'"></head><body><a href="./showcase/index.html">Go</a></body></html>'
        s_ok = f'<!doctype html><html><head><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; img-src \'self\' data:; script-src \'self\'; style-src \'unsafe-inline\'"></head><body><img src="media/sample.png" alt="ok"><a href="MEDIA.md">M</a><a href="{BLOB_MAIN_PREFIX}README.md">R</a><script defer src="playground_core.js"></script></body></html>'
        negs = (
            ("s", f"{BLOB_MAIN_PREFIX}README.md", f"{BLOB_MAIN_PREFIX}does/not/exist.py", "does/not/exist.py"),
            ("s", "default-src 'none'", "default-src *; report-to default-src 'none'", "default-src"),
            ("s", "script-src 'self'", "script-src 'self' 'unsafe-inline'", "script-src"),
            ("s", '<script defer src="playground_core.js"></script>', "<script>alert(1)</script>", "inline <script>"),
            ("s", '<script defer src="playground_core.js"></script>', '<script type="module" src="playground_core.js"></script>', "module"),
            ("s", '<a href="MEDIA.md">M</a>', '<a href="MEDIA.md" onclick="alert(1)">M</a>', "on*"),
            ("s", '<a href="MEDIA.md">M</a>', '<a href="javascript:alert(1)">M</a>', "javascript:"),
            ("s", "media/sample.png", "media", "non-file image asset"),
            ("r", "</body>", '<script src="showcase/playground_core.js"></script></body>', "forbidden on zero-script"),
        )
        for with_git in (True, False):
            with self.subTest(with_git=with_git):
                with TemporaryDirectory(prefix="showcase-link-parity-") as tmp:
                    root = Path(tmp)
                    if with_git: (root / ".git").mkdir(); (root / ".git/HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
                    (root / "README.md").write_text("# Sample\n", encoding="utf-8")
                    (root / "docs/showcase/media").mkdir(parents=True)
                    (root / "docs/showcase/MEDIA.md").write_text("# Media\n", encoding="utf-8")
                    (root / "docs/showcase/playground_core.js").write_text("/* ok */\n", encoding="utf-8")
                    (root / "docs/showcase/media/sample.png").write_bytes(b"\x89PNG\r\n\x1a\n")
                    rh, sh = root / "docs/index.html", root / "docs/showcase/index.html"
                    rh.write_text(r_ok, encoding="utf-8"); sh.write_text(s_ok, encoding="utf-8")
                    self.assertEqual(validate_showcase_tree(root), [])
                    for tgt, old, new, needle in negs:
                        rh.write_text(r_ok.replace(old, new) if tgt == "r" else r_ok, encoding="utf-8")
                        sh.write_text(s_ok.replace(old, new) if tgt == "s" else s_ok, encoding="utf-8")
                        errs = validate_showcase_tree(root)
                        self.assertTrue(any(needle in e for e in errs), (tgt, needle, errs))


if __name__ == "__main__":
    unittest.main()
