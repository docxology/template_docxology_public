"""Documentation integrity tests: local Markdown links and index coverage."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def _markdown_files() -> list[Path]:
    files = [ROOT / "README.md", ROOT / "AGENTS.md", ROOT / "CONTRIBUTING.md", ROOT / "CHANGELOG.md"]
    files += sorted((ROOT / "docs").rglob("*.md"))
    return [p for p in files if p.is_file()]


def test_relative_markdown_links_resolve() -> None:
    broken: list[str] = []
    for path in _markdown_files():
        text = path.read_text(encoding="utf-8")
        for target in LINK.findall(text):
            value = target.split("#", 1)[0].strip()
            if not value or value.startswith(("http://", "https://", "mailto:")):
                continue
            if value.startswith("<") and value.endswith(">"):
                value = value[1:-1]
            resolved = (path.parent / value).resolve()
            if not resolved.exists():
                broken.append(f"{path.relative_to(ROOT)} -> {target}")
    assert broken == []


def test_documentation_index_lists_top_level_and_guides() -> None:
    index = (ROOT / "docs" / "documentation-index.md").read_text(encoding="utf-8")
    expected = [p.name for p in (ROOT / "docs").glob("*.md")]
    expected += [f"guides/{p.name}" for p in (ROOT / "docs" / "guides").glob("*.md")]
    missing = [name for name in expected if name not in index]
    assert missing == []


def test_required_doc_pages_exist() -> None:
    for rel in (
        "docs/README.md",
        "docs/documentation-index.md",
        "docs/repository-standard.md",
        "docs/verification.md",
        "docs/manuscript/README.md",
        "docs/api/README.md",
    ):
        assert (ROOT / rel).is_file(), rel


def test_no_machine_local_paths_in_tracked_docs() -> None:
    machine_path = re.compile(r"/(?:Users|home)/[A-Za-z0-9._-]+")
    offenders = []
    for path in _markdown_files():
        if machine_path.search(path.read_text(encoding="utf-8")):
            offenders.append(str(path.relative_to(ROOT)))
    assert offenders == []
