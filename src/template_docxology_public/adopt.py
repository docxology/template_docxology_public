"""Adopt the docxology public-repository standard in an existing repository.

The adopter performs conservative, additive remediation: it only creates files
that are missing and never overwrites existing repository files. Generated
documents are factual starting points derived from repository metadata; agents
and maintainers refine domain-specific prose, tests, and packaging afterward.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import UTC, datetime
from pathlib import Path

import yaml

from .compliance import _is_license_stub, audit_repo
from .versioning import citation_version, is_valid_version, package_version, pyproject_version

STANDARD_ROOT = Path(__file__).resolve().parents[2]
# Digest of the distributed Apache text, independent of installation layout.
_APACHE_SHA256 = "5cd3e603c8a267a7217a5e6dd1ed30628e965da8d1d50792acba48b1966b00c6"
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
    detected_version = version or pyproject_version(root)
    if not detected_version and (root / "package.json").is_file():
        package = json.loads(_read(root / "package.json"))
        if not isinstance(package, dict):
            raise ValueError("package.json must contain an object")
        detected_version = package.get("version")
    detected_version = detected_version or package_version(root)[1] or citation_version(root)
    fallback = "0.1.0" if is_private else datetime.now(UTC).strftime("%Y.%m.%d")
    version_value = str(detected_version or fallback)
    if not is_valid_version(version_value):
        raise ValueError("Expected a SemVer or CalVer version for adoption")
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


def _standard_text(relpath: str) -> str:
    root = Path(os.environ.get("DOCXOLOGY_STANDARD_ROOT") or STANDARD_ROOT)
    candidate = root / relpath
    if not candidate.is_file():
        raise FileNotFoundError(f"Missing standard file {candidate}. Set DOCXOLOGY_STANDARD_ROOT to a complete checkout.")
    text = candidate.read_text(encoding="utf-8")
    if not text.strip() or (relpath == "LICENSE" and _is_license_stub(text)):
        raise ValueError(f"Empty or incomplete standard file: {candidate}")
    return text


def _check_missing_license(root: Path, private: bool, repo_url: str) -> None:
    """Check existing citation and CodeMeta declarations before proposing license terms."""
    expected_url = f"{repo_url}/blob/HEAD/LICENSE"
    permitted = (expected_url,) if private else (expected_url, "Apache-2.0", "https://spdx.org/licenses/Apache-2.0")
    for filename in ("CITATION.cff", "codemeta.json"):
        path = root / filename
        if not path.is_file():
            continue
        try:
            data = yaml.safe_load(_read(path)) if filename == "CITATION.cff" else json.loads(_read(path))
        except (ValueError, yaml.YAMLError) as error:
            raise ValueError(f"Cannot verify license in {filename}") from error
        if not isinstance(data, dict) or any(
            data[key] not in permitted for key in ("license", "license-url") if key in data
        ):
            raise ValueError(f"Provide a LICENSE consistent with {filename} before adoption")


def _project_files(meta: dict[str, object]) -> dict[str, str]:
    name = str(meta["name"])
    title = str(meta["title"])
    desc = str(meta["description"])
    version = str(meta["version"])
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
    files["docs/repository-standard.md"] = _standard_text("docs/repository-standard.md")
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
`CITATION.cff`, and a numbered `CHANGELOG.md` heading. Mark the heading as
planned until release. For unpublished Template exports, preserve the last
release citation as described in the repository standard.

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
    files[f"docs/releases/v{version}.md"] = f"""# v{version} (planned)

Draft adoption notes for `{name}`.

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
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [{version}] (planned)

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
    root = Path(str(meta["root"]))
    if not (root / "LICENSE").is_file():
        _check_missing_license(root, is_private, str(meta["repo_url"]))
        if is_private:
            files["LICENSE"] = """Copyright (c) 2026 Daniel Ari Friedman / Active Inference Institute.

PRIVATE REPOSITORY — ALL RIGHTS RESERVED.

This repository and its contents are confidential and proprietary. No part of
it may be published, distributed, sublicensed, or reproduced without prior
written permission from the copyright holder. This file satisfies the
repository-standard license surface for private docxology repositories; it does
not grant an open-source license.
"""
        else:
            files["LICENSE"] = _standard_text("LICENSE")
    # Only attribute Apache-2.0 to the exact license distributed with this checkout.
    license_text = files.get("LICENSE") or _read(root / "LICENSE")
    apache = not is_private and hashlib.sha256(license_text.encode("utf-8")).hexdigest() == _APACHE_SHA256
    if "LICENSE" in files and not is_private and not apache:
        raise ValueError("Provide a LICENSE for custom public terms before adoption")
    license_url = "https://spdx.org/licenses/Apache-2.0" if apache else f"{meta['repo_url']}/blob/HEAD/LICENSE"
    if not (root / "CITATION.cff").is_file():
        if not is_private and not apache:
            raise ValueError("Provide CITATION.cff with the correct public license before adoption")
        license_field = f'license-url: "{license_url}"' if is_private else "license: Apache-2.0"
        files["CITATION.cff"] = f"""cff-version: 1.2.0
message: "If you use this software, please cite it using the metadata below."
title: {json.dumps(title, ensure_ascii=False)}
type: software
authors:
  - given-names: "Daniel Ari"
    family-names: "Friedman"
    affiliation: "Active Inference Institute"
    orcid: "https://orcid.org/0000-0001-6232-9096"
repository-code: "{meta['repo_url']}"
url: "{meta['repo_url']}"
{license_field}
version: "{version}"
"""
    files["codemeta.json"] = json.dumps(
        {
            "@context": "https://doi.org/10.5063/schema/codemeta-2.0",
            "@type": "SoftwareSourceCode",
            "name": name,
            "description": desc,
            "version": version,
            "license": license_url,
            "codeRepository": meta["repo_url"],
            "author": [{"@type": "Person", "givenName": "Daniel Ari", "familyName": "Friedman"}],
        },
        indent=2,
    ) + "\n"
    files["compliance_profile.yaml"] = _standard_text("compliance_profile.yaml")
    if not (Path(str(meta["root"])) / "pyproject.toml").is_file():
        package = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "repository"
        files["pyproject.toml"] = f"""[project]
name = "{package}"
version = "{version}"
description = {json.dumps(desc, ensure_ascii=False)}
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


def _create_file(root: Path, rel: str, text: str) -> None:
    """Create one new file without following replaced parent directories."""
    path = Path(rel)
    if os.open not in os.supports_dir_fd or not hasattr(os, "O_NOFOLLOW"):
        raise OSError("Writing requires directory descriptors and O_NOFOLLOW")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    parent = os.open(root, flags)
    try:
        for part in path.parts[:-1]:
            try:
                os.mkdir(part, dir_fd=parent)
            except FileExistsError:
                pass
            child = os.open(part, flags, dir_fd=parent)
            os.close(parent)
            parent = child
        mode = 0o755 if rel == "run.sh" else 0o644
        fd = os.open(path.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode, dir_fd=parent)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(text)
    finally:
        os.close(parent)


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
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise NotADirectoryError(root)
    meta = detect_metadata(root, version=version, description=description, private=private)
    config = root / "docs" / "manuscript" / "config.yaml"
    if config.is_file():
        try:
            data = yaml.safe_load(_read(config))
        except yaml.YAMLError as error:
            raise ValueError("Invalid manuscript config") from error
        publication = data.get("publication") if isinstance(data, dict) else None
        visibility = publication.get("visibility") if isinstance(publication, dict) else None
        if meta["private"] and not visibility and not (root / "CITATION.cff").is_file():
            raise ValueError("Declare private manuscript visibility before generating a private citation")
        if visibility and visibility != ("private" if meta["private"] else "public"):
            raise ValueError("Manuscript visibility conflicts with adoption mode")
    planned = _project_files(meta)
    created: list[str] = []
    skipped: list[str] = []
    for rel in sorted(planned):
        target = root / rel
        if Path(rel).is_absolute() or ".." in Path(rel).parts:
            raise ValueError(f"Invalid adoption path: {rel}")
        current = root
        for part in Path(rel).parts:
            current = current / part
            if current.is_symlink():
                raise ValueError(f"Refusing symbolic link: {current}")
            if current != target and current.exists() and not current.is_dir():
                raise NotADirectoryError(current)
        if target.exists():
            if not target.is_file():
                raise ValueError(f"Expected a regular file: {target}")
            skipped.append(rel)
        else:
            created.append(rel)
    if write:
        for rel in created:
            _create_file(root, rel, planned[rel])
    report = audit_repo(root) if write else None
    return {"root": str(root), "write": write, "metadata": {k: (str(v) if k == "root" else v) for k, v in meta.items()}, "created": created, "skipped": skipped, "audit": report}
