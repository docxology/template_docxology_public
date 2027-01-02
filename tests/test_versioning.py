"""Tests for version consistency checks."""

from __future__ import annotations

from pathlib import Path

from template_docxology_public.versioning import (
    changelog_versions,
    check_versioning,
    citation_version,
    is_valid_version,
    package_version,
    pyproject_version,
)

ROOT = Path(__file__).resolve().parents[1]


def test_reference_repository_versions_are_consistent() -> None:
    assert pyproject_version(ROOT) == "2027.01.02"
    assert citation_version(ROOT) == "2027.01.02"
    assert package_version(ROOT, "template_docxology_public") == ("template_docxology_public", "2027.01.02")
    assert changelog_versions(ROOT)[0] == "2027.01.02"
    result = check_versioning(ROOT)
    assert result["ok"] is True
    assert result["version"] == "2027.01.02"


def test_version_shapes() -> None:
    for value in ("0.1.0", "1.2.3-rc.1", "2026.12.25", "2026.12.25.2"):
        assert is_valid_version(value), value
    for value in ("v0.1.0", "1.0", "2026-12-25", "", None):
        assert not is_valid_version(value), value


def test_package_version_mismatch_fails(repo_copy: Path) -> None:
    init = repo_copy / "src" / "template_docxology_public" / "__init__.py"
    init.write_text(init.read_text(encoding="utf-8").replace('__version__ = "2027.01.02"', '__version__ = "0.2.0"'), encoding="utf-8")
    result = check_versioning(repo_copy)
    checks = {c["check"]: c for c in result["checks"]}
    assert checks["versioning.package"]["status"] == "fail"
    assert result["ok"] is False


def test_citation_and_changelog_mismatch_fail(repo_copy: Path) -> None:
    citation = repo_copy / "CITATION.cff"
    citation.write_text(citation.read_text(encoding="utf-8").replace('version: "2027.01.02"', 'version: "0.9.9"'), encoding="utf-8")
    changelog = repo_copy / "CHANGELOG.md"
    changelog.write_text(changelog.read_text(encoding="utf-8").replace("## [2027.01.02]", "## [0.0.9]"), encoding="utf-8")
    checks = {c["check"]: c for c in check_versioning(repo_copy)["checks"]}
    assert checks["versioning.citation"]["status"] == "fail"
    assert checks["versioning.changelog.latest"]["status"] == "fail"


def test_invalid_version_format_fails(repo_copy: Path) -> None:
    pyproject = repo_copy / "pyproject.toml"
    pyproject.write_text(pyproject.read_text(encoding="utf-8").replace('version = "2027.01.02"', 'version = "v0.1"'), encoding="utf-8")
    checks = {c["check"]: c for c in check_versioning(repo_copy)["checks"]}
    assert checks["versioning.format"]["status"] == "fail"


def test_grouped_changelog_headings_are_ignored(repo_copy: Path) -> None:
    changelog = repo_copy / "CHANGELOG.md"
    text = changelog.read_text(encoding="utf-8").replace(
        "## [2027.01.02] (planned)",
        "## Study editions\n\n### [2027.01.02] (planned)\n\n## Python package\n\n### [0.1.0] - 2026-12-25",
    )
    changelog.write_text(text, encoding="utf-8")
    versions = changelog_versions(repo_copy)
    assert versions == ["2027.01.02", "0.1.0", "2026.12.30", "2026.12.29", "0.1.0"]
    assert check_versioning(repo_copy)["ok"] is True


def test_dynamic_hatch_version_is_read(tmp_path: Path) -> None:
    repo = tmp_path / "dyn"
    (repo / "blake").mkdir(parents=True)
    (repo / "pyproject.toml").write_text(
        '[project]\nname = "dyn"\ndynamic = ["version"]\n\n[tool.hatch.version]\npath = "blake/version.py"\n',
        encoding="utf-8",
    )
    (repo / "blake" / "version.py").write_text('__version__ = "0.7.0"\n', encoding="utf-8")
    assert pyproject_version(repo) == "0.7.0"


def test_dynamic_setuptools_attr_version_is_read(tmp_path: Path) -> None:
    repo = tmp_path / "dyn2"
    (repo / "src" / "pkg").mkdir(parents=True)
    (repo / "pyproject.toml").write_text(
        '[project]\nname = "dyn2"\ndynamic = ["version"]\n\n[tool.setuptools.dynamic]\nversion = {attr = "pkg.__version__"}\n',
        encoding="utf-8",
    )
    (repo / "src" / "pkg" / "__init__.py").write_text('__version__ = "2026.12.26"\n', encoding="utf-8")
    assert pyproject_version(repo) == "2026.12.26"


def test_dual_release_lines_accept_declared_version(repo_copy: Path) -> None:
    changelog = repo_copy / "CHANGELOG.md"
    text = changelog.read_text(encoding="utf-8").replace(
        "## [2027.01.02] (planned)",
        "## Study editions\n\n### [2027.01.02] (planned)\n\n## Python package\n\n### [0.1.0] - 2026-12-25",
    )
    changelog.write_text(text, encoding="utf-8")
    assert check_versioning(repo_copy)["ok"] is True


def test_missing_unreleased_section_is_warning(repo_copy: Path) -> None:
    changelog = repo_copy / "CHANGELOG.md"
    changelog.write_text(changelog.read_text(encoding="utf-8").replace("## [Unreleased]\n", ""), encoding="utf-8")
    checks = {c["check"]: c for c in check_versioning(repo_copy)["checks"]}
    assert checks["versioning.changelog.unreleased"]["status"] == "warn"


def test_public_citation_requires_license_identifier(repo_copy: Path) -> None:
    citation = repo_copy / "CITATION.cff"
    text = citation.read_text(encoding="utf-8").replace("license: Apache-2.0", "license-url: https://example.org/LICENSE")
    citation.write_text(text, encoding="utf-8")
    checks = {c["check"]: c for c in check_versioning(repo_copy)["checks"]}
    assert checks["versioning.citation.license"]["status"] == "fail"
