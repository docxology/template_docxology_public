# Changelog

All notable changes to `template_docxology_public` are recorded here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project uses [Calendar Versioning](https://calver.org/).

## [Unreleased]

### Added

- Additive standard adopter (`scripts/adopt_standard.py`,
  `template_docxology_public.adopt`): plans or writes missing standard files
  (docs tree, manuscript sources, API docs, metadata, tests/CI baseline) for an
  existing repository without overwriting existing files, then reports the
  compliance audit. Used by the docxology public-repo compliance campaign.

### Fixed

- Version checker (`changelog_versions`, `check_versioning`) now recognises
  version headings at `##`–`####` that begin with a digit, ignoring grouped
  section headings such as `## Study editions` or `## Python package`, and
  requires the declared version to appear among released headings rather than
  assuming the first heading is newest (fixes false failure on
  `CrossTalk-study`-style dual-release changelogs).
- `pyproject_version` now resolves dynamic project versions declared through
  `[tool.hatch.version].path` or `[tool.setuptools.dynamic].version.attr`
  (fixes false failure on `blake`-style `dynamic = ["version"]` projects).
- Adopter supports private repositories (`--private` or a `Private/` path):
  writes a proprietary private-notice `LICENSE` when missing and a private,
  publication-forbidden manuscript publication block; used for the docxology
  private-repository compliance campaign.

## [2026.12.29] (planned)

### Changed

- Use calendar versions in the form `YYYY.MM.DD`, with an optional same-day revision. Earlier release identifiers remain unchanged.

## [0.1.0] - 2026-12-25

### Added

- Initial public-repository standard for the docxology fleet, aligned with
  `docxology/template`.
- Conformance checker (`scripts/check_compliance.py`) covering required root
  files, `docs/`, `docs/manuscript/`, `docs/api/`, tests, CI, versioning, and
  README signals.
- Manuscript validator and renderer (`scripts/render_manuscript.py`) for
  `docs/manuscript/` with Markdown, HTML, and optional PDF output plus a
  deterministic render manifest.
- Version consistency checker (`scripts/check_versioning.py`) across
  `pyproject.toml`, the package `__version__`, `CITATION.cff`, and
  `CHANGELOG.md`.
- API documentation generator (`scripts/build_api_docs.py`) writing
  `docs/api/index.md`.
- Example manuscript, guides, architecture and verification documentation,
  repository standard, tests, and GitHub Actions CI workflow.
