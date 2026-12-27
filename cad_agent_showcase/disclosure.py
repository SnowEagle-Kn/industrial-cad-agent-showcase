"""Inspect the public source tree without loading the code under inspection."""

import ast
import os
from pathlib import Path
import re
import subprocess


FORBIDDEN_IMPORTS = frozenset({
    "ocp", "cadquery", "ezdxf", "fitz", "pymupdf", "pil", "numpy", "scipy",
    "matplotlib", "cv2", "trimesh", "shapely", "svgwrite", "reportlab", "pypdf",
})
PRIVATE_DIRS = frozenset({".claude", ".codex", ".agents", ".gemini", "vendor", "runtime-contracts"})
HOST_PATH = re.compile(
    r"(?i)(?<![a-z0-9])[a-z]:[\\/]+(?:users|claude)(?![\w.-])"
    r"|(?<![a-z0-9])[a-z]:[\\/]+[a-z_.-][a-z0-9_. -]{1,48}[\\/]"
    r"|(?:^|[ \t\"'])/(?:Users|home)/[^/\s]+"
)
PRIVATE_CODE_NAME = re.compile(r"[\w.-]+\.py\b")
EMAIL_CANDIDATE = re.compile(
    r"(?i)(?<![a-z0-9._%+-])[a-z0-9._%+-]+@([a-z0-9-]+(?:\.[a-z0-9-]+)+)(?![a-z0-9-]|\.[a-z0-9-])"
)
ALLOWED_EMAIL_DOMAINS = frozenset({"users.noreply.github.com", "example.com"})
AI_ATTRIBUTION = re.compile(
    r"(?i)executing\s+developer\s*:\s*" + "cod" + "ex|"
    + "cod" + r"ex\s*<|\b" + "cod" + r"ex\s+development\s+agent\b"
)
INTERNAL_JARGON = re.compile(
    r"\bB" + r"3\b|\bCAD-" + r"PUBLIC-CLOSEOUT\b|\bU0[1-9]\b|\bU1[0-5]\b"
    r"|LICENSE-" + r"PENDING|\bpublic_" + r"release_ready\b"
    r"|pending_" + r"local|pending_" + r"remote|Shadow" + r"Sim|\bF0" + r"37\b|实现-" + r"数学建模路线"
)
ARCHIVE_TRANSIENT_DIRS = frozenset({"__pycache__", ".venv", "demo-output"})


def _source_paths(root: Path) -> list[str]:
    if (root / ".git").exists():
        command = ["git", "-C", os.fspath(root), "ls-files", "--cached", "--full-name", "-z"]
        raw = subprocess.run(command, check=True, capture_output=True).stdout
        return sorted(set(raw.decode("utf-8").split("\0")) - {""})
    paths = []
    for directory, folders, files in os.walk(root):
        current = Path(directory)
        for name in folders[:]:
            path = current / name
            if path.is_symlink():
                paths.append(path.relative_to(root).as_posix())
                folders.remove(name)
            elif name == "__pycache__" or (current == root and name in ARCHIVE_TRANSIENT_DIRS):
                folders.remove(name)
        paths.extend((current / name).relative_to(root).as_posix() for name in files)
    return sorted(paths)


def _private_marker(text: str, filenames: tuple[str, ...], terms: tuple[str, ...], *, is_binary: bool = False) -> str | None:
    if HOST_PATH.search(text):
        return "private host path"
    if any(m.group(1).casefold() not in ALLOWED_EMAIL_DOMAINS for m in EMAIL_CANDIDATE.finditer(text)):
        return "disallowed email address"
    if AI_ATTRIBUTION.search(text):
        return "disallowed attribution marker"
    if not is_binary and INTERNAL_JARGON.search(text):
        return "internal governance jargon"
    folded = text.casefold()
    if any(word and word in folded for word in terms):
        return "restricted source marker"
    for match in PRIVATE_CODE_NAME.finditer(text):
        filename = match.group()
        if not filename.isascii() or filename.casefold() in filenames:
            return "restricted source filename"
    return None


def _import_violations(data: bytes, path: str) -> list[str]:
    try:
        tree = ast.parse(data, filename=path)
    except (SyntaxError, ValueError):
        return [f"{path}: Python source could not be parsed"]
    findings = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and not node.level:
            modules = [node.module or ""]
        else:
            continue
        if any(module.split(".", 1)[0].casefold() in FORBIDDEN_IMPORTS for module in modules):
            findings.append(f"{path}:{node.lineno}: prohibited CAD/media import")
    return findings


def _inspect_file(path: Path, label: str, filenames: tuple[str, ...], terms: tuple[str, ...]) -> list[str]:
    try:
        data = path.read_bytes()
    except OSError:
        return [f"{label}: could not inspect source file"]
    is_utf16 = data.startswith((b"\xff\xfe", b"\xfe\xff"))
    is_binary = (not is_utf16) and (b"\x00" in data)
    contents = data.decode("utf-16", errors="ignore") if is_utf16 else data.decode("utf-8", errors="replace")
    findings = []
    private_content = _private_marker(contents, filenames, terms, is_binary=is_binary)
    if private_content:
        findings.append(f"{label}: {private_content}")
    if path.suffix.casefold() == ".py":
        findings.extend(_import_violations(data, label))
    return findings


def scan_file(path, *, private_filenames=(), private_terms=()) -> list[str]:
    """Audit a single file using the repository disclosure rules."""
    target = Path(path)
    filenames = tuple(word.casefold() for word in private_filenames)
    terms = tuple(word.casefold() for word in private_terms)
    private_name = _private_marker(target.name, filenames, terms)
    if private_name:
        return [f"{target.name}: {private_name}"]
    if target.is_symlink() or not target.is_file():
        return [f"{target.name}: unreadable file"]
    return _inspect_file(target, target.name, filenames, terms)


def scan_repository(root, *, private_filenames=(), private_terms=()) -> list[str]:
    """Check every tracked source, or every file in an extracted source snapshot."""
    root = Path(root).resolve()
    filenames = tuple(word.casefold() for word in private_filenames)
    terms = tuple(word.casefold() for word in private_terms)
    try:
        paths = _source_paths(root)
    except (OSError, subprocess.CalledProcessError, UnicodeError):
        return ["Could not enumerate the Git index"]
    if not paths:
        return ["Source tree is empty or unreadable"]
    findings = []
    for index, name in enumerate(paths, 1):
        path = root / name
        private_name = _private_marker(name, filenames, terms)
        if private_name or any(part.casefold() in PRIVATE_DIRS for part in Path(name).parts):
            findings.append(f"Source entry {index}: {private_name or 'restricted source directory'}")
        elif path.is_symlink() or not path.resolve().is_relative_to(root) or not path.is_file():
            findings.append(f"Source entry {index}: unreadable file or path outside the source tree")
        else:
            findings.extend(_inspect_file(path, name, filenames, terms))
    return findings
