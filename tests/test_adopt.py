"""Tests for the additive standard adopter."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest
import yaml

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
    before = datetime.now(UTC).strftime("%Y.%m.%d")
    meta = detect_metadata(repo)
    assert meta["name"] == "demo_repo"
    assert meta["version"] in {before, datetime.now(UTC).strftime("%Y.%m.%d")}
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
    (repo / "LICENSE").write_text("Custom terms\n", encoding="utf-8")
    (repo / "CITATION.cff").write_text("title: Custom citation\n", encoding="utf-8")
    (repo / "codemeta.json").write_text('{"name": "Custom metadata"}\n', encoding="utf-8")
    before = {item: item.read_bytes() for item in repo.iterdir()}
    adopt(repo, write=True, private=True)
    for item, content in before.items():
        assert item.read_bytes() == content


@pytest.mark.parametrize("private", [None, True])
def test_private_repo_gets_proprietary_license_and_private_publication(tmp_path: Path, private: bool | None) -> None:
    repo = tmp_path / ("Private" if private is None else "other") / "demo_private"
    repo.mkdir(parents=True)
    (repo / "README.md").write_text(
        "# demo_private\n\nA private research utility. See docs/, tests, license and citation.\n",
        encoding="utf-8",
    )
    result = adopt(repo, write=True, private=private)
    assert result["metadata"]["private"] is True
    assert result["audit"]["ok"] is True
    assert "PRIVATE REPOSITORY" in (repo / "LICENSE").read_text(encoding="utf-8")
    config = (repo / "docs" / "manuscript" / "config.yaml").read_text(encoding="utf-8")
    assert "visibility: private" in config
    citation = yaml.safe_load((repo / "CITATION.cff").read_text(encoding="utf-8"))
    codemeta = json.loads((repo / "codemeta.json").read_text(encoding="utf-8"))
    assert "license" not in citation
    assert citation["license-url"] == codemeta["license"] == f"{citation['repository-code']}/blob/HEAD/LICENSE"


def test_audit_passes_after_adoption(tmp_path: Path) -> None:
    repo = _bare_repo(tmp_path)
    adopt(repo, write=True)
    report = audit_repo(repo)
    assert report["score"]["required_failed"] == 0


def test_public_adoption_uses_checkout_assets(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DOCXOLOGY_STANDARD_ROOT", raising=False)
    monkeypatch.chdir(tmp_path)
    repo = _bare_repo(tmp_path)
    (repo / "LICENSE").unlink()
    result = adopt(repo, write=True, private=False)
    assert result["audit"]["ok"] is True
    for rel in ("LICENSE", "docs/repository-standard.md", "compliance_profile.yaml"):
        assert (repo / rel).read_bytes() == (ROOT / rel).read_bytes()
    citation = yaml.safe_load((repo / "CITATION.cff").read_text(encoding="utf-8"))
    codemeta = json.loads((repo / "codemeta.json").read_text(encoding="utf-8"))
    assert citation["license"] == "Apache-2.0"
    assert codemeta["license"] == "https://spdx.org/licenses/Apache-2.0"


def _standard_copy(tmp_path: Path) -> Path:
    standard = tmp_path / "standard"
    (standard / "docs").mkdir(parents=True)
    for rel in ("LICENSE", "docs/repository-standard.md", "compliance_profile.yaml"):
        shutil.copyfile(ROOT / rel, standard / rel)
    return standard


def test_adoption_honors_standard_override(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    standard = _standard_copy(tmp_path)
    monkeypatch.setenv("DOCXOLOGY_STANDARD_ROOT", str(standard))
    rel = "docs/repository-standard.md"
    (standard / rel).write_text("# Local standard\n", encoding="utf-8")
    repo = _bare_repo(tmp_path)
    adopt(repo, write=True)
    assert (repo / rel).read_text(encoding="utf-8") == "# Local standard\n"


@pytest.mark.parametrize("missing", ["LICENSE", "docs/repository-standard.md", "compliance_profile.yaml"])
def test_missing_standard_asset_stops_before_writing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, missing: str
) -> None:
    standard = _standard_copy(tmp_path)
    (standard / missing).unlink()
    monkeypatch.setenv("DOCXOLOGY_STANDARD_ROOT", str(standard))
    repo = _bare_repo(tmp_path)
    (repo / "LICENSE").unlink()
    with pytest.raises(FileNotFoundError, match=missing):
        adopt(repo, write=True, private=False)
    assert list(repo.iterdir()) == [repo / "README.md"]


@pytest.mark.parametrize("content", ["  \n", "Apache License, Version 2.0\n"])
def test_incomplete_license_is_a_cli_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, content: str) -> None:
    standard = _standard_copy(tmp_path)
    (standard / "LICENSE").write_text(content, encoding="utf-8")
    monkeypatch.setenv("DOCXOLOGY_STANDARD_ROOT", str(standard))
    repo = _bare_repo(tmp_path)
    (repo / "LICENSE").unlink()
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "adopt_standard.py"), "--root", str(repo), "--write"],
        text=True,
        capture_output=True,
        check=False,
        timeout=15,
    )
    assert result.returncode == 2
    assert "LICENSE" in result.stderr and "Traceback" not in result.stderr
    assert list(repo.iterdir()) == [repo / "README.md"]


def test_planned_version_and_quoted_title(tmp_path: Path) -> None:
    repo = _bare_repo(tmp_path)
    title = 'The "data" project'
    (repo / "README.md").write_text(f"# {title}\n", encoding="utf-8")
    result = adopt(repo, write=True, version="2.0.0+build.5")
    cff = yaml.safe_load((repo / "CITATION.cff").read_bytes())
    assert cff["title"] == title
    assert cff["version"] == result["metadata"]["version"] == "2.0.0+build.5"
    assert "date-released" not in cff
    assert "dateCreated" not in json.loads((repo / "codemeta.json").read_bytes())
    assert "## [2.0.0+build.5] (planned)" in (repo / "CHANGELOG.md").read_text()


def test_public_existing_terms_are_not_relabelled(tmp_path: Path) -> None:
    repo = _bare_repo(tmp_path)
    (repo / "LICENSE").write_text("Custom terms\n")
    with pytest.raises(ValueError, match="correct public license"):
        adopt(repo, write=True)
    assert sorted(item.name for item in repo.iterdir()) == ["LICENSE", "README.md"]
    (repo / "CITATION.cff").write_text('version: "1.3.0"\nlicense: MIT\n')
    adopt(repo, write=True)
    meta = json.loads((repo / "codemeta.json").read_bytes())
    assert meta["license"] == "https://github.com/docxology/demo_repo/blob/HEAD/LICENSE"
    assert meta["version"] == "1.3.0"


def test_unrelated_license_url_cannot_satisfy_private_rule(tmp_path: Path) -> None:
    repo = _bare_repo(tmp_path)
    adopt(repo, write=True, private=True)
    path = repo / "CITATION.cff"
    cff = yaml.safe_load(path.read_bytes())
    cff["license-url"] = "https://example.org/LICENSE"
    path.write_text(yaml.safe_dump(cff))
    checks = {item["id"]: item for item in audit_repo(repo)["checks"]}
    assert checks["versioning.citation.license"]["status"] == "fail"


def test_visibility_conflict_aborts_before_writing(tmp_path: Path) -> None:
    repo = _bare_repo(tmp_path)
    config = repo / "docs/manuscript/config.yaml"
    config.parent.mkdir(parents=True)
    config.write_text("publication:\n  visibility: public\n")
    with pytest.raises(ValueError, match="visibility"):
        adopt(repo, private=True, write=True)
    assert not (repo / "CHANGELOG.md").exists()


@pytest.mark.parametrize("version", ["1.2.3/../../../outside", "1.2.3\n"])
def test_unsafe_version_stops_before_writing(tmp_path: Path, version: str) -> None:
    repo = _bare_repo(tmp_path)
    with pytest.raises(ValueError, match="version"):
        adopt(repo, write=True, version=version)
    assert sorted(item.name for item in repo.iterdir()) == ["LICENSE", "README.md"]


def test_adopt_requires_existing_target(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        adopt(tmp_path / "missing", write=True)
    assert not (tmp_path / "missing").exists()


@pytest.mark.parametrize("link", ["docs", "CITATION.cff", "tests"])
def test_symlinks_abort_before_writing(tmp_path: Path, link: str) -> None:
    repo = _bare_repo(tmp_path)
    target = tmp_path / "external"
    if link != "CITATION.cff":
        target.mkdir()
    (repo / link).symlink_to(target)
    with pytest.raises(ValueError, match="symbolic link"):
        adopt(repo, write=True)
    assert not target.exists() or not list(target.iterdir())
    assert not (repo / "CHANGELOG.md").exists()


def test_installed_adopter_uses_override_without_adjacent_license(tmp_path: Path) -> None:
    standard = _standard_copy(tmp_path)
    repo = _bare_repo(tmp_path)
    (repo / "LICENSE").unlink()
    package = "template_docxology_public"
    site = tmp_path / "install" / "site-packages"
    shutil.copytree(ROOT / "src" / package, site / package)
    snippet = (
        "import os, sys; from pathlib import Path; "
        "sys.path.insert(0, sys.argv[1]); "
        "os.environ['DOCXOLOGY_STANDARD_ROOT'] = sys.argv[2]; "
        "from template_docxology_public.adopt import adopt, STANDARD_ROOT; "
        "assert not (STANDARD_ROOT / 'LICENSE').exists(); "
        "assert adopt(Path(sys.argv[3]), write=True)['audit']['ok']"
    )
    subprocess.run(
        [sys.executable, "-I", "-B", "-c", snippet, str(site), str(standard), str(repo)],
        cwd=tmp_path,
        check=True,
        timeout=30,
    )
    assert (repo / "LICENSE").read_bytes() == (ROOT / "LICENSE").read_bytes()
    assert yaml.safe_load((repo / "CITATION.cff").read_bytes())["license"] == "Apache-2.0"


@pytest.mark.parametrize(("private", "license_name"), [(False, "MIT"), (True, "Apache-2.0")])
@pytest.mark.parametrize("metadata", ["CITATION.cff", "codemeta.json"])
def test_missing_license_respects_existing_terms(tmp_path: Path, private: bool, license_name: str, metadata: str) -> None:
    repo = _bare_repo(tmp_path)
    (repo / "LICENSE").unlink()
    record = {"license": license_name}
    (repo / metadata).write_text(json.dumps(record) if metadata.endswith(".json") else yaml.safe_dump(record))
    before = {f: f.read_bytes() for f in repo.iterdir()}
    with pytest.raises(ValueError, match="Provide a LICENSE"):
        adopt(repo, write=True, private=private)
    assert before == {f: f.read_bytes() for f in repo.iterdir()}


def test_missing_private_visibility_precedes_citation_generation(tmp_path: Path) -> None:
    repo = _bare_repo(tmp_path)
    config = repo / "docs/manuscript/config.yaml"
    config.parent.mkdir(parents=True)
    config.write_text("paper: {title: Example}\n")
    with pytest.raises(ValueError, match="private manuscript visibility"):
        adopt(repo, write=True, private=True)
    assert not (repo / "CITATION.cff").exists()
    assert not (repo / "CHANGELOG.md").exists()


def test_existing_citation_cannot_authorize_custom_default(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    standard = _standard_copy(tmp_path)
    (standard / "LICENSE").write_text("Different public terms\n")
    monkeypatch.setenv("DOCXOLOGY_STANDARD_ROOT", str(standard))
    repo = _bare_repo(tmp_path)
    (repo / "LICENSE").unlink()
    (repo / "CITATION.cff").write_text("license: Apache-2.0\n")
    before = {p: p.read_bytes() for p in repo.iterdir()}
    with pytest.raises(ValueError, match="custom public terms"):
        adopt(repo, write=True)
    assert before == {p: p.read_bytes() for p in repo.iterdir()}
