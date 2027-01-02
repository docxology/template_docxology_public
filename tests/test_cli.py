"""CLI tests for the docxology public-repository standard."""

from __future__ import annotations

import json
import subprocess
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


def test_both_render_commands_reject_unknown_formats_before_writing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    output = tmp_path / "existing"
    output.mkdir()
    combined = output / "_combined_manuscript.md"
    combined.write_bytes(b"previous output")
    args = ["--root", str(ROOT), "--formats", "md,htlm", "--output-dir", str(output)]

    assert main(["manuscript", "render", *args]) == 2
    captured = capsys.readouterr()
    assert not captured.out
    assert "unsupported manuscript formats: htlm" in captured.err

    completed = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "render_manuscript.py"), *args],
        capture_output=True,
        text=True,
        check=False,
        timeout=15,
    )
    assert completed.returncode == 2
    assert "unsupported manuscript formats: htlm" in completed.stderr
    assert combined.read_bytes() == b"previous output"
    assert list(output.iterdir()) == [combined]


def test_fleet_command(tmp_path: Path, repo_copy: Path, capsys: pytest.CaptureFixture[str]) -> None:
    fleet = tmp_path / "fleet"
    fleet.mkdir()
    (fleet / "repo").symlink_to(repo_copy, target_is_directory=True)
    assert main(["audit", "--fleet", str(fleet), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert len(data) == 1 and data[0]["ok"] is True


def test_scripts_run_from_checkout() -> None:
    completed = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_versioning.py"), "--root", str(ROOT)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    assert "version=2027.01.02" in completed.stdout
    assert __version__ == "2027.01.02"


@pytest.mark.parametrize(
    "kind,message",
    [("missing", "fleet directory does not exist"), ("file", "not a fleet directory"), ("empty", "no repositories found")],
)
def test_both_fleet_commands_reject_invalid_targets(
    tmp_path: Path, kind: str, message: str, capsys: pytest.CaptureFixture[str]
) -> None:
    target = tmp_path / "fleet"
    if kind == "file":
        target.touch()
    elif kind == "empty":
        (target / "unrelated").mkdir(parents=True)
    assert main(["audit", "--fleet", str(target), "--json"]) == 2
    captured = capsys.readouterr()
    assert not captured.out
    assert message in captured.err and str(target) in captured.err
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_compliance.py"), "--fleet", str(target)],
        text=True,
        capture_output=True,
        check=False,
        timeout=15,
    )
    assert result.returncode == 2
    assert not result.stdout
    assert message in result.stderr and str(target) in result.stderr
    assert "Traceback" not in result.stderr
