"""Tests for manuscript validation, rendering, and manifest verification."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from template_docxology_public.manuscript import (
    check_manuscript,
    load_config,
    render_manuscript,
    validate_manuscript,
)

ROOT = Path(__file__).resolve().parents[1]


def test_config_and_validation_pass_on_reference_manuscript() -> None:
    config = load_config(ROOT)
    assert config["paper"]["title"]
    checks = validate_manuscript(ROOT)
    assert all(c["status"] != "fail" for c in checks)


def test_render_markdown_and_html_is_deterministic(tmp_path: Path) -> None:
    first = render_manuscript(ROOT, tmp_path / "out1", formats=("md", "html"))
    second = render_manuscript(ROOT, tmp_path / "out2", formats=("md", "html"))
    assert first["outputs"]["_combined_manuscript.md"] == second["outputs"]["_combined_manuscript.md"]
    assert first["outputs"]["manuscript.html"] == second["outputs"]["manuscript.html"]
    assert (tmp_path / "out1" / "manuscript.html").read_text(encoding="utf-8").lstrip().startswith("<!DOCTYPE html>")
    manifest = json.loads((tmp_path / "out1" / "render_manifest.json").read_text(encoding="utf-8"))
    assert manifest["schema"] == "docxology-manuscript-render/2"
    assert manifest["version"] == "2026.12.29"
    assert len(manifest["sources"]) == 6


def test_check_manuscript_passes_after_render_and_fails_on_drift(repo_copy: Path, tmp_path: Path) -> None:
    out = tmp_path / "rendered"
    render_manuscript(repo_copy, out, formats=("md", "html"))
    assert all(c["status"] != "fail" for c in check_manuscript(repo_copy, out))

    section = repo_copy / "docs" / "manuscript" / "01_introduction.md"
    section.write_text(section.read_text(encoding="utf-8") + "\nAdded after render.\n", encoding="utf-8")
    drifted = {c["check"]: c for c in check_manuscript(repo_copy, out)}
    assert drifted["manuscript.render.sources"]["status"] == "fail"


def test_check_manuscript_without_manifest_fails(repo_copy: Path, tmp_path: Path) -> None:
    checks = {c["check"]: c for c in check_manuscript(repo_copy, tmp_path / "missing")}
    assert checks["manuscript.render.manifest"]["status"] == "fail"


def test_missing_section_fails_validation(repo_copy: Path) -> None:
    (repo_copy / "docs" / "manuscript" / "02_standard.md").unlink()
    checks = {c["check"]: c for c in validate_manuscript(repo_copy)}
    assert checks["manuscript.files.exist"]["status"] == "fail"


def test_placeholder_fails_validation(repo_copy: Path) -> None:
    section = repo_copy / "docs" / "manuscript" / "03_verification.md"
    section.write_text(section.read_text(encoding="utf-8") + "\nResult: {{pending_value}}\n", encoding="utf-8")
    checks = {c["check"]: c for c in validate_manuscript(repo_copy)}
    assert checks["manuscript.placeholders"]["status"] == "fail"


def test_escaping_section_path_fails_validation(repo_copy: Path) -> None:
    config = repo_copy / "docs" / "manuscript" / "config.yaml"
    text = config.read_text(encoding="utf-8").replace("  - 99_references.md", "  - ../conf.py")
    config.write_text(text, encoding="utf-8")
    checks = {c["check"]: c for c in validate_manuscript(repo_copy)}
    assert checks["manuscript.files"]["status"] == "fail"


def test_render_refuses_invalid_manuscript(repo_copy: Path, tmp_path: Path) -> None:
    (repo_copy / "docs" / "manuscript" / "config.yaml").write_text("paper: {}\nfiles: []\n", encoding="utf-8")
    with pytest.raises(ValueError):
        render_manuscript(repo_copy, tmp_path / "out", formats=("md", "html"))
