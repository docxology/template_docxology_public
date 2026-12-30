"""Tests for the repository compliance auditor."""

from __future__ import annotations

from pathlib import Path

from template_docxology_public.compliance import audit_fleet, audit_repo, format_markdown, json_dump

ROOT = Path(__file__).resolve().parents[1]


def test_self_audit_passes_all_required_checks() -> None:
    report = audit_repo(ROOT)
    assert report["ok"] is True
    assert report["score"]["required_failed"] == 0
    failed = [c for c in report["checks"] if c["level"] == "required" and c["status"] != "pass"]
    assert failed == []


def test_missing_license_fails_required_check(repo_copy: Path) -> None:
    (repo_copy / "LICENSE").unlink()
    report = audit_repo(repo_copy)
    assert report["ok"] is False
    by_id = {c["id"]: c for c in report["checks"]}
    assert by_id["files.required.LICENSE"]["status"] == "fail"


def test_missing_tests_fails_and_docs_warns(repo_copy: Path) -> None:
    for path in (repo_copy / "tests").glob("test_*.py"):
        path.unlink()
    (repo_copy / "codemeta.json").unlink()
    report = audit_repo(repo_copy)
    by_id = {c["id"]: c for c in report["checks"]}
    assert by_id["tests.suite"]["status"] == "fail"
    assert by_id["files.recommended.codemeta.json"]["status"] == "warn"
    assert report["ok"] is False


def test_ci_must_invoke_tests(repo_copy: Path) -> None:
    workflow = repo_copy / ".github" / "workflows" / "ci.yml"
    workflow.write_text("name: CI\non: [push]\njobs:\n  noop:\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo hi\n", encoding="utf-8")
    report = audit_repo(repo_copy)
    by_id = {c["id"]: c for c in report["checks"]}
    assert by_id["ci.workflow"]["status"] == "pass"
    assert by_id["ci.runs-tests"]["status"] == "fail"
    assert by_id["ci.checks-manuscript"]["status"] == "warn"


def test_readme_signals_are_required(repo_copy: Path) -> None:
    (repo_copy / "README.md").write_text("# Demo\n\nA minimal project.\n", encoding="utf-8")
    report = audit_repo(repo_copy)
    by_id = {c["id"]: c for c in report["checks"]}
    for token in ("docs/", "test", "license", "citation"):
        assert by_id[f"readme.{token}"]["status"] == "fail"


def test_manuscript_failures_propagate_to_compliance(repo_copy: Path) -> None:
    (repo_copy / "docs" / "manuscript" / "references.bib").unlink()
    report = audit_repo(repo_copy)
    by_id = {c["id"]: c for c in report["checks"]}
    assert by_id["manuscript.references"]["status"] == "fail"
    assert report["ok"] is False


def test_profile_override_changes_required_files(repo_copy: Path) -> None:
    profile = repo_copy / "compliance_profile.yaml"
    profile.write_text(
        "standard: custom-profile\nstandard_version: '9.9'\n"
        "required_files:\n  - README.md\n  - LICENSE\n"
        "required_directories:\n  - docs\n  - tests\n"
        "recommended_files: []\n",
        encoding="utf-8",
    )
    report = audit_repo(repo_copy)
    assert report["standard"] == "custom-profile"
    assert report["ok"] is True
    ids = {c["id"] for c in report["checks"]}
    assert "files.required.pyproject.toml" not in ids


def test_markdown_and_json_reports_are_stable(repo_copy: Path) -> None:
    (repo_copy / "docs" / "verification.md").unlink()
    report = audit_repo(repo_copy)
    markdown = format_markdown(report)
    assert "FAIL" in markdown
    assert "files.required.docs/verification.md" in markdown
    payload = json_loads(json_dump(report))
    assert payload["ok"] is False
    assert payload["score"]["required_failed"] >= 1


def test_fleet_audit_discovers_repositories(tmp_path: Path, repo_copy: Path) -> None:
    fleet = tmp_path / "fleet"
    fleet.mkdir()
    (fleet / "good").symlink_to(repo_copy, target_is_directory=True)
    (fleet / "not-a-repo").mkdir()
    reports = audit_fleet(fleet)
    assert [r["repo"] for r in reports] == ["good"]
    assert reports[0]["ok"] is True


def json_loads(text: str) -> dict:
    import json

    return json.loads(text)


def test_legacy_license_stub_fails_required_check(repo_copy: Path) -> None:
    (repo_copy / "LICENSE").write_text("Apache License, Version 2.0\n", encoding="utf-8")
    report = audit_repo(repo_copy)
    assert report["ok"] is False
    by_id = {c["id"]: c for c in report["checks"]}
    assert by_id["files.required.LICENSE"]["status"] == "fail"
