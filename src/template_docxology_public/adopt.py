"""Adopt the docxology public-repository standard in an existing repository.

The adopter performs conservative, additive remediation: it only creates files
that are missing and never overwrites existing repository files. Generated
documents are factual starting points derived from repository metadata; agents
and maintainers refine domain-specific prose, tests, and packaging afterward.
"""

from __future__ import annotations

import json
import os
import re
import tomllib
from pathlib import Path

import yaml

from .compliance import audit_repo

STANDARD_ROOT = Path(
    os.environ.get(
        "DOCXOLOGY_STANDARD_ROOT",
        "/Volumes/GitVault/Username/docxology/Public/template_docxology_public",
    )
)
DATE = "2026-12-26"
DEFAULT_AUTHOR = "Daniel Ari Friedman"
DEFAULT_EMAIL = "daniel@activeinference.institute"


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def _first_paragraph(readme: str) -> str:
    for block in re.split(r"\n\s*\n", readme):
        text = block.strip()
        if not text or text.startswith(("#", "!", "[![", "<", "---", "```", "|")):
            continue
        cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
        cleaned = re.sub(r"[*_`>#]", "", cleaned).strip()
        if len(cleaned) > 20:
            return " ".join(cleaned.split())[:280]
    return ""


def detect_metadata(
    root: Path,
    version: str | None = None,
    description: str | None = None,
    private: bool | None = None,
) -> dict[str, object]:
    """Infer repository metadata used to generate standard scaffolding."""
    root = Path(root).resolve()
    is_private = ("Private" in root.parts) if private is None else bool(private)
    readme = _read(root / "README.md")
    title = ""
    heading = re.search(r"^#\s+(.+)$", readme, re.MULTILINE)
    if heading:
        title = heading.group(1).strip()
    desc = description or _first_paragraph(readme) or f"{root.name} — a docxology repository."
    detected_version = version
    if not detected_version and (root / "pyproject.toml").is_file():
        try:
            detected_version = tomllib.loads(_read(root / "pyproject.toml")).get("project", {}).get("version")
        except tomllib.TOMLDecodeError:
            detected_version = None
    if not detected_version and (root / "package.json").is_file():
        try:
            detected_version = json.loads(_read(root / "package.json")).get("version")
        except json.JSONDecodeError:
            detected_version = None
    if not detected_version:
        match = re.search(r"^version:\s*[\"']?([^\"'\s#]+)", _read(root / "CITATION.cff"), re.MULTILINE)
        if match:
            detected_version = match.group(1)
    version_value = str(detected_version or "0.1.0")
    packages = sorted(p.parent.name for p in (root / "src").glob("*/__init__.py")) if (root / "src").is_dir() else []
    has_python = bool(packages) or bool(list(root.glob("*.py"))) or (root / "pyproject.toml").is_file()
    has_node = (root / "package.json").is_file()
    language = "node" if has_node and not has_python else ("python" if has_python else ("node" if has_node else "other"))
    tests = [p for p in (root / "tests").rglob("test_*.py")] if (root / "tests").is_dir() else []
    return {
        "root": root,
        "name": root.name,
        "title": title or root.name,
        "description": desc,
        "version": version_value,
        "packages": packages,
        "language": language,
        "has_tests": bool(tests),
        "private": is_private,
        "repo_url": f"https://github.com/docxology/{root.name}",
    }


def _standard_text(relpath: str, fallback: str) -> str:
    candidate = STANDARD_ROOT / relpath
    if candidate.is_file():
        return candidate.read_text(encoding="utf-8")
    return fallback


def _project_files(meta: dict[str, object]) -> dict[str, str]:
    name = str(meta["name"])
    title = str(meta["title"])
    desc = str(meta["description"])
    version = str(meta["version"])
    version_heading = re.sub(r"(?<=[0-9A-Za-z])[-+](?=[0-9A-Za-z])", "-", version)
    language = str(meta["language"])
    packages = list(meta["packages"])  # type: ignore[arg-type]
    test_cmd = "npm test" if language == "node" else "python -m pytest -q"
    package_list = ", ".join(f"`{p}`" for p in packages) if packages else "the repository modules"
    files: dict[str, str] = {}

    files["docs/README.md"] = f"""# Documentation — {name}

{desc}

## Map

- [repository-standard.md](repository-standard.md) — the docxology public-repository standard this repository follows.
- [documentation-index.md](documentation-index.md) — full documentation index.
- [verification.md](verification.md) — reproducible verification commands.
- [guides/getting-started.md](guides/getting-started.md) — setup and checks.
- [guides/testing.md](guides/testing.md) — test layout and CI.
- [guides/manuscript-rendering.md](guides/manuscript-rendering.md) — manuscript validation and rendering.
- [guides/versioning-and-releases.md](guides/versioning-and-releases.md) — versioning and release checklist.
- [manuscript/README.md](manuscript/README.md) — paper sources (`docs/manuscript/`).
- [api/README.md](api/README.md) — API reference (`docs/api/`).
- [releases/v{version}.md](releases/v{version}.md) — release notes.
"""
    files["docs/documentation-index.md"] = f"""# Documentation index — {name}

| Document | Purpose |
| --- | --- |
| [README.md](README.md) | Documentation front door |
| [repository-standard.md](repository-standard.md) | Public-repository standard |
| [documentation-index.md](documentation-index.md) | This index |
| [verification.md](verification.md) | Verification commands and evidence |
| [guides/getting-started.md](guides/getting-started.md) | Setup and local checks |
| [guides/testing.md](guides/testing.md) | Tests and CI |
| [guides/manuscript-rendering.md](guides/manuscript-rendering.md) | Manuscript validation and rendering |
| [guides/versioning-and-releases.md](guides/versioning-and-releases.md) | Versioning and releases |
| [manuscript/README.md](manuscript/README.md) | Manuscript build instructions |
| [api/README.md](api/README.md) | API reference overview |
| [api/index.md](api/index.md) | API index |
| [releases/v{version}.md](releases/v{version}.md) | Release notes v{version} |
"""
    files["docs/repository-standard.md"] = _standard_text(
        "docs/repository-standard.md",
        "# docxology public-repository standard\n\nThis repository follows the docxology public-repository standard.\n",
    )
    files["docs/verification.md"] = f"""# Verification — {name}

Run these checks from a clean checkout:

```bash
{test_cmd}
```

| Surface | Verified by |
| --- | --- |
| Tests | `{test_cmd}` |
| Manuscript sources | files listed in `docs/manuscript/config.yaml` exist, are non-empty, and contain no unresolved placeholders |
| Documentation | `docs/` pages and local links resolve |
| Versioning | version `{version}` is consistent across metadata files |

## Expected results

Tests pass and the repository satisfies the required checks of
`docs/repository-standard.md`. Record exact command output when changing
results, figures, or manuscript claims.
"""
    files["docs/guides/getting-started.md"] = f"""# Getting started

{desc}

## Run the local checks

```bash
{test_cmd}
```

Inspect [../verification.md](../verification.md) for what each check proves and
[../repository-standard.md](../repository-standard.md) for the repository
contract.
"""
    files["docs/guides/testing.md"] = f"""# Testing

Tests live under `tests/` and run with:

```bash
{test_cmd}
```

CI in `.github/workflows/` invokes the test suite. Keep tests deterministic,
offline, and based on real files or crafted temporary fixtures.
"""
    files["docs/guides/manuscript-rendering.md"] = """# Manuscript rendering

Manuscript sources live in `docs/manuscript/`:

- `config.yaml` — paper metadata (`paper.title`, `paper.version`, `authors`, `files`)
- `references.bib` — bibliography
- sections listed in `files`
- `figures/` — figure assets or registry

Validate that every listed section exists, is non-empty, and has no unresolved
placeholders (`{{token}}` or `<<TOKEN>>`). Render the manuscript offline to
Markdown/HTML (and PDF when Pandoc and XeLaTeX are available), describing the
rendered outputs with SHA-256 digests in a deterministic manifest.
"""
    files["docs/guides/versioning-and-releases.md"] = f"""# Versioning and releases

`{name}` uses Semantic Versioning (or CalVer `YYYY.MM.DD[.N]`). The version
must agree in `pyproject.toml`, the package `__version__` when present,
`CITATION.cff`, and the newest released `CHANGELOG.md` heading.

Current version: `{version}`.

Before release: regenerate derived docs, run tests, add release notes under
`docs/releases/`, and tag only with maintainer authorization. Never move or
delete tags or minted DOIs.
"""
    files["docs/api/README.md"] = f"""# API reference — {name}

This directory documents the public API surface of {name}: {package_list}.

- [index.md](index.md) — module and entry-point index.
"""
    api_rows = "\n".join(f"| `{p}` | package under `src/` |" for p in packages) or "| repository top level | modules and scripts |"
    files["docs/api/index.md"] = f"""# API index — {name}

Generated-by-hand starting point; refine with the repository's real public API.

| Unit | Location |
| --- | --- |
{api_rows}

Document each public function or CLI entry point with its signature, inputs,
outputs, and a short example.
"""
    files[f"docs/releases/v{version}.md"] = f"""# v{version} — {DATE}

Initial repository-standard compliance release for `{name}`.

- Added the documentation tree (`docs/`, `docs/manuscript/`, `docs/api/`,
  `docs/guides/`), citation and changelog metadata, tests/CI baseline, and
  version alignment at `{version}`.
"""
    files["docs/manuscript/README.md"] = f"""# Manuscript — {name}

Sources for the `{name}` manuscript:

- `config.yaml` — metadata and ordered `files`
- `references.bib` — bibliography
- sections listed in `config.yaml`
- `figures/` — figure assets or registry

Validate and render offline; rendered output belongs under `output/` and is
never hand-edited.
"""
    is_private = bool(meta.get("private"))
    publication = (
        {"journal": "Private repository manuscript", "visibility": "private", "publication": "forbidden"}
        if is_private
        else {"journal": "Public project manuscript", "visibility": "public"}
    )
    files["docs/manuscript/config.yaml"] = yaml.safe_dump(
        {
            "paper": {"title": title, "version": version},
            "authors": [{"name": DEFAULT_AUTHOR, "orcid": "0000-0001-6232-9096", "affiliation": "Active Inference Institute"}],
            "keywords": ["docxology", name],
            "publication": publication,
            "files": ["00_abstract.md", "01_introduction.md", "02_methods.md", "03_results.md", "04_discussion.md", "99_references.md"],
        },
        sort_keys=False,
        allow_unicode=True,
    )
    files["docs/manuscript/references.bib"] = f"""@misc{{{re.sub(r'[^a-z0-9]', '', name.lower())}_repo,
  title        = {{{title}}},
  author       = {{Friedman, Daniel Ari}},
  year         = {{2026}},
  howpublished = {{\\url{{{meta['repo_url']}}}}}
}}

@misc{{docxology_template,
  title        = {{docxology/template: Research Project Template}},
  author       = {{Friedman, Daniel Ari}},
  year         = {{2026}},
  howpublished = {{\\url{{https://github.com/docxology/template}}}}
}}

@article{{smith2016software,
  title   = {{Software Citation Principles}},
  author  = {{Smith, Arfon M. and Katz, Daniel S. and Niemeyer, Kyle E.}},
  journal = {{PeerJ Computer Science}},
  year    = {{2016}},
  volume  = {{2}},
  pages   = {{e86}},
  doi     = {{10.7717/peerj-cs.86}}
}}
"""
    files["docs/manuscript/00_abstract.md"] = f"""# Abstract

{desc}

This manuscript records the purpose, structure, and verification surface of
`{name}` at version `{version}`. Domain-specific results and limitations are
documented in the repository README and `docs/` pages.
"""
    files["docs/manuscript/01_introduction.md"] = f"""# Introduction

`{name}` is a docxology repository. {desc}

The repository follows the docxology public-repository standard: documentation
lives under `docs/`, manuscript sources under `docs/manuscript/`, API
documentation under `docs/api/`, and verification is reproducible from the
tracked tests and configuration.
"""
    files["docs/manuscript/02_methods.md"] = """# Methods and repository structure

The repository is organized around reproducible source, configuration, tests,
and documentation. Verification commands and expected outcomes are recorded in
`docs/verification.md`. Manuscript metadata is declared in
`docs/manuscript/config.yaml` and the bibliography in
`docs/manuscript/references.bib`.
"""
    files["docs/manuscript/03_results.md"] = """# Results and artifacts

This section summarizes the repository's tracked artifacts. Quantitative
results, figures, and domain analyses are reported in the repository README
and documentation and must be backed by committed evidence; do not add
unsupported claims here.
"""
    files["docs/manuscript/04_discussion.md"] = f"""# Discussion and limitations

The standard-compliance surfaces added to `{name}` improve discoverability,
reproducibility, and maintainability. They do not substitute for domain review
or for validating scientific claims. Remaining limitations should be recorded
alongside the relevant analyses in the repository documentation.
"""
    files["docs/manuscript/99_references.md"] = """# References

The bibliography is maintained in `references.bib` (repository citation,
docxology/template, and software citation principles).
"""
    files["docs/manuscript/figures/README.md"] = """# Manuscript figures

Place figure assets or a figure registry here. Rendered copies belong under
`output/` and must not be hand-edited.
"""
    files["CONTRIBUTING.md"] = f"""# Contributing to {name}

1. Read [AGENTS.md](AGENTS.md) and [docs/repository-standard.md](docs/repository-standard.md).
2. Create a focused branch from `main`.
3. Keep code, docs, manuscript, tests, and `CHANGELOG.md` in sync.
4. Run the local checks in [docs/verification.md](docs/verification.md).
5. Open a pull request with problem, change, and validation evidence. Required
   CI checks must pass; do not bypass gates.
"""
    files["CHANGELOG.md"] = f"""# Changelog

All notable changes to `{name}` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [{version_heading}] - {DATE}

### Added

- Docxology public-repository standard surfaces: `docs/`, `docs/manuscript/`,
  `docs/api/`, `docs/guides/`, verification notes, citation metadata, tests/CI
  baseline, and version alignment.
"""
    files["AGENTS.md"] = f"""# AGENTS.md — {name}

Working rules for human and AI contributors.

- Follow [docs/repository-standard.md](docs/repository-standard.md) and keep
  `docs/`, `docs/manuscript/`, `docs/api/`, tests, CI, and version metadata in sync.
- Never hand-edit generated artifacts; regenerate from their producers.
- Keep version `{version}` consistent across `pyproject.toml`, package
  `__version__`, `CITATION.cff`, and `CHANGELOG.md`.
- No force-push, no moving tags, no secrets in tracked files, no bypassing
  failing gates.
- Verify with the commands in [docs/verification.md](docs/verification.md).
"""
    if not (Path(str(meta["root"])) / "LICENSE").is_file():
        if is_private:
            files["LICENSE"] = f"""Copyright (c) 2026 Daniel Ari Friedman / Active Inference Institute.

PRIVATE REPOSITORY — ALL RIGHTS RESERVED.

This repository and its contents are confidential and proprietary. No part of
it may be published, distributed, sublicensed, or reproduced without prior
written permission from the copyright holder. This file satisfies the
repository-standard license surface for private docxology repositories; it does
not grant an open-source license.
"""
        else:
            files["LICENSE"] = _standard_text("LICENSE", "Apache License, Version 2.0\n")
    if not (Path(str(meta["root"])) / "CITATION.cff").is_file():
        files["CITATION.cff"] = f"""cff-version: 1.2.0
message: "If you use this software, please cite it using the metadata below."
title: "{title}"
type: software
authors:
  - given-names: "Daniel Ari"
    family-names: "Friedman"
    affiliation: "Active Inference Institute"
    orcid: "https://orcid.org/0000-0001-6232-9096"
repository-code: "{meta['repo_url']}"
url: "{meta['repo_url']}"
license: Apache-2.0
version: "{version}"
date-released: "{DATE}"
"""
    files["codemeta.json"] = json.dumps(
        {
            "@context": "https://doi.org/10.5063/schema/codemeta-2.0",
            "@type": "SoftwareSourceCode",
            "name": name,
            "description": desc,
            "version": version,
            "license": "https://spdx.org/licenses/Apache-2.0",
            "codeRepository": meta["repo_url"],
            "author": [{"@type": "Person", "givenName": "Daniel Ari", "familyName": "Friedman"}],
            "dateCreated": DATE,
        },
        indent=2,
    ) + "\n"
    files["compliance_profile.yaml"] = _standard_text(
        "compliance_profile.yaml",
        "standard: docxology-public-repository-standard\nstandard_version: '0.1.0'\n",
    )
    if not (Path(str(meta["root"])) / "pyproject.toml").is_file():
        package = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "repository"
        files["pyproject.toml"] = f"""[project]
name = "{package}"
version = "{version}"
description = "{desc.replace('"', "'")}"
requires-python = ">=3.11"
dependencies = []
"""
    if not meta["has_tests"]:
        files["tests/test_repository_standard.py"] = f"""\"\"\"Repository-standard sanity tests for {name}.\"\"\"

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_required_docs_exist() -> None:
    for rel in (
        "docs/README.md",
        "docs/repository-standard.md",
        "docs/documentation-index.md",
        "docs/verification.md",
        "docs/manuscript/config.yaml",
        "docs/manuscript/references.bib",
        "docs/api/README.md",
    ):
        assert (ROOT / rel).is_file(), rel


def test_manuscript_sections_exist() -> None:
    text = (ROOT / "docs" / "manuscript" / "config.yaml").read_text(encoding="utf-8")
    assert "files:" in text
"""
    workflow_exists = any((Path(str(meta["root"])) / ".github" / "workflows").glob("*.y*ml"))
    if not workflow_exists:
        if language == "node":
            run = "npm ci || npm install\n          npm test"
            setup = "      - uses: actions/setup-node@v4\n        with:\n          node-version: 20"
        else:
            run = "python -m pip install --upgrade pip\n          python -m pip install pytest pyyaml\n          python -m pytest -q"
            setup = "      - uses: actions/setup-python@v5\n        with:\n          python-version: '3.12'"
        files[".github/workflows/ci.yml"] = f"""name: CI

on:
  push:
    branches: [main]
  pull_request:
  workflow_dispatch:

permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
{setup}
      - name: Run tests
        run: |
          {run}
"""
    files["run.sh"] = """#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -m pytest -q
"""
    return files


def adopt(
    root: Path,
    *,
    write: bool = False,
    version: str | None = None,
    description: str | None = None,
    private: bool | None = None,
) -> dict[str, object]:
    """Add missing standard files without overwriting existing ones.

    Returns a plan/report: created (or planned when write=False), skipped files,
    metadata, and the compliance audit after writing.
    """
    root = Path(root).resolve()
    meta = detect_metadata(root, version=version, description=description, private=private)
    planned = _project_files(meta)
    created: list[str] = []
    skipped: list[str] = []
    for rel in sorted(planned):
        target = root / rel
        if target.exists():
            skipped.append(rel)
            continue
        created.append(rel)
        if write:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(planned[rel], encoding="utf-8")
            if rel == "run.sh":
                target.chmod(0o755)
    report = audit_repo(root) if write else None
    return {"root": str(root), "write": write, "metadata": {k: (str(v) if k == "root" else v) for k, v in meta.items()}, "created": created, "skipped": skipped, "audit": report}
