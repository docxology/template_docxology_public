"""CLI tests for the docxology public-repository standard."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from template_docxology_public import STANDARD_NAME, STANDARD_VERSION, __version__
from template_docxology_public.cli import main

ROOT = Path(__file__).resolve().parents[1]


def test_audit_json_exit_zero(capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["audit", "--root", str(ROOT), "--json"])
    out = capsys.readouterr().out
    assert code == 0
    report = json.loads(out)
    assert report["ok"] is True
    assert report["standard"] == STANDARD_NAME
    assert report["standard_version"] == STANDARD_VERSION


def test_audit_markdown_reports_failure(repo_copy: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (repo_copy / "README.md").unlink()
    code = main(["audit", "--root", str(repo_copy)])
    out = capsys.readouterr().out
    assert code == 1
    assert "FAIL" in out
    assert "files.required.README.md" in out


def test_version_and_manuscript_commands(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    assert main(["version", "--root", str(ROOT)]) == 0
    text = capsys.readouterr().out
    assert "ok=True" in text
    assert main(["manuscript", "validate", "--root", str(ROOT)]) == 0
    assert main(["manuscript", "render", "--root", str(ROOT), "--formats", "md,html", "--output-dir", str(tmp_path / "out")]) == 0
    assert main(["manuscript", "check", "--root", str(ROOT), "--output-dir", str(tmp_path / "out")]) == 0


def test_fleet_command(tmp_path: Path, repo_copy: Path, capsys: pytest.CaptureFixture[str]) -> None:
    fleet = tmp_path / "fleet"
    fleet.mkdir()
    (fleet / "repo").symlink_to(repo_copy, target_is_directory=True)
    assert main(["audit", "--fleet", str(fleet), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert len(data) == 1 and data[0]["ok"] is True


def test_scripts_run_from_checkout() -> None:
    import subprocess

    completed = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_versioning.py"), "--root", str(ROOT)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    assert "version=2026.12.29" in completed.stdout
    assert __version__ == "2026.12.29"
