"""Shared fixtures for the template_docxology_public test suite."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
IGNORE = shutil.ignore_patterns(
    ".git",
    "output",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".coverage",
    "*.egg-info",
)


@pytest.fixture()
def repo_copy(tmp_path: Path) -> Path:
    """Return a writable copy of this conforming repository."""
    destination = tmp_path / "repo"
    shutil.copytree(ROOT, destination, ignore=IGNORE)
    return destination
