"""Tests for the additive standard adopter."""

from __future__ import annotations

from pathlib import Path

from template_docxology_public.adopt import adopt, detect_metadata
from template_docxology_public.compliance import audit_repo

ROOT = Path(__file__).resolve().parents[1]


def _bare_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "demo_repo"
    repo.mkdir()
    (repo / "README.md").write_text(
        "# demo_repo\n\nA small research utility for testing standard adoption. See docs/, tests, license and citation.\n",
        encoding="utf-8",
    )
    (repo / "LICENSE").write_text((ROOT / "LICENSE").read_text(encoding="utf-8"), encoding="utf-8")
    return repo


def test_detects_metadata(tmp_path: Path) -> None:
    repo = _bare_repo(tmp_path)
    meta = detect_metadata(repo)
    assert meta["name"] == "demo_repo"
    assert meta["version"] == "0.1.0"
    assert meta["description"].startswith("A small research utility")


def test_dry_run_plans_without_writing(tmp_path: Path) -> None:
    repo = _bare_repo(tmp_path)
    result = adopt(repo, write=False)
    assert result["audit"] is None
    assert "docs/README.md" in result["created"]
    assert not (repo / "docs").exists()


def test_write_brings_bare_repo_to_required_compliance(tmp_path: Path) -> None:
    repo = _bare_repo(tmp_path)
    (repo / "README.md").write_text(
        "# demo_repo\n\nA small research utility for testing standard adoption. Read the docs/, run tests, see license and citation.\n",
        encoding="utf-8",
    )
    result = adopt(repo, write=True)
    assert result["audit"]["ok"] is True, [c for c in result["audit"]["checks"] if c["status"] == "fail"]
    assert (repo / "docs" / "manuscript" / "config.yaml").is_file()
    assert (repo / "tests" / "test_repository_standard.py").is_file()
    assert (repo / ".github" / "workflows" / "ci.yml").is_file()
    assert (repo / "CHANGELOG.md").is_file()


def test_never_overwrites_existing_files(tmp_path: Path) -> None:
    repo = _bare_repo(tmp_path)
    existing = "# Custom README\n\ndocs/ tests license citation — keep me.\n"
    (repo / "README.md").write_text(existing, encoding="utf-8")
    adopt(repo, write=True)
    assert (repo / "README.md").read_text(encoding="utf-8") == existing


def test_private_repo_gets_proprietary_license_and_private_publication(tmp_path: Path) -> None:
    repo = tmp_path / "Private" / "demo_private"
    repo.mkdir(parents=True)
    (repo / "README.md").write_text(
        "# demo_private\n\nA private research utility. See docs/, tests, license and citation.\n",
        encoding="utf-8",
    )
    result = adopt(repo, write=True)
    assert result["metadata"]["private"] is True
    assert result["audit"]["ok"] is True
    assert "PRIVATE REPOSITORY" in (repo / "LICENSE").read_text(encoding="utf-8")
    config = (repo / "docs" / "manuscript" / "config.yaml").read_text(encoding="utf-8")
    assert "visibility: private" in config


def test_audit_passes_after_adoption(tmp_path: Path) -> None:
    repo = _bare_repo(tmp_path)
    adopt(repo, write=True)
    report = audit_repo(repo)
    assert report["score"]["required_failed"] == 0
