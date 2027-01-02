"""Tests for manuscript validation, rendering, and manifest verification."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from template_docxology_public.compliance import audit_repo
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
    assert manifest["version"] == "2027.01.02"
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


@pytest.mark.parametrize("key,filename", [("bibliography", "references.bib"), ("config", "config.yaml")])
@pytest.mark.parametrize("change", ["edit", "remove_file", "remove_digest"])
def test_check_requires_current_input_digests(repo_copy: Path, key: str, filename: str, change: str) -> None:
    render_manuscript(repo_copy, formats=("md",))
    path = repo_copy / "docs" / "manuscript" / filename
    if change == "edit":
        with path.open("a", encoding="utf-8") as stream:
            stream.write("\n# Edited\n" if key == "config" else "\n@misc{extra, title={Extra}}\n")
    elif change == "remove_file":
        path.unlink()
    else:
        manifest = repo_copy / "output" / "manuscript" / "render_manifest.json"
        data = json.loads(manifest.read_text(encoding="utf-8"))
        del data[key]
        manifest.write_text(json.dumps(data), encoding="utf-8")

    checks = {item["check"]: item for item in check_manuscript(repo_copy)}
    check_id = f"manuscript.render.{key}"
    assert checks[check_id]["status"] == "fail"
    assert checks["manuscript.render.outputs"]["status"] == "pass"
    if change == "edit":
        report = audit_repo(repo_copy)
        assert report["ok"] is True
        by_id = {item["id"]: item for item in report["checks"]}
        assert by_id[check_id]["status"] == "warn"


@pytest.mark.parametrize("change", ["omit", "extra", "add_section"])
def test_manifest_section_list_matches_config(repo_copy: Path, tmp_path: Path, change: str) -> None:
    out = tmp_path / "rendered"
    data = render_manuscript(repo_copy, out, formats=("md",))
    base = repo_copy / "docs" / "manuscript"
    if change == "omit":
        del data["sources"]["01_introduction.md"]
    elif change == "extra":
        (base / "extra.md").write_bytes((base / "01_introduction.md").read_bytes())
        data["sources"]["extra.md"] = data["sources"]["01_introduction.md"]
    else:
        (base / "extra.md").write_text("# Extra\n", encoding="utf-8")
        with (base / "config.yaml").open("a", encoding="utf-8") as config:
            config.write("\n  - extra.md\n")
    (out / "render_manifest.json").write_text(json.dumps(data), encoding="utf-8")
    checks = {item["check"]: item for item in check_manuscript(repo_copy, out)}
    assert checks["manuscript.render.sources"]["status"] == "fail"
    if change == "add_section":
        assert checks["manuscript.render.config"]["status"] == "fail"


@pytest.mark.parametrize("change", ["absent", "empty", "list", "outside", "omitted_html", "bad_formats", "forged_skip"])
def test_exact_rendered_outputs(repo_copy: Path, tmp_path: Path, change: str) -> None:
    out = tmp_path / "rendered"
    data = render_manuscript(repo_copy, out, formats=("md", "html"))
    if change == "absent":
        del data["outputs"]
    elif change == "empty":
        data["outputs"] = {}
    elif change == "list":
        data["outputs"] = ["_combined_manuscript.md"]
    elif change == "outside":
        data["outputs"]["../rendered/manuscript.html"] = data["outputs"]["manuscript.html"]
    elif change == "omitted_html":
        del data["outputs"]["manuscript.html"]
    elif change == "bad_formats":
        data["formats"] = "html"
    else:
        data["skipped"] = ["html"]
    (out / "render_manifest.json").write_text(json.dumps(data), encoding="utf-8")
    checks = {item["check"]: item for item in check_manuscript(repo_copy, out)}
    assert checks["manuscript.render.outputs"]["status"] == "fail"
