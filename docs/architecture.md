# Architecture

`template_docxology_public` is deliberately small: one Python package, four
thin script entry points, a documentation tree, a manuscript, and a test suite.
It separates the *standard* (documentation + profile), the *checker* (library
and CLI), and the *exemplar repository* (this repository's own files).

## Components

| Component | Location | Responsibility |
| --- | --- | --- |
| Standard text | [`repository-standard.md`](repository-standard.md) | Normative MUST/SHOULD requirements for docxology public repositories |
| Compliance profile | [`../compliance_profile.yaml`](../compliance_profile.yaml) | Declarative file/directory profile consumed by the checker |
| Compliance engine | `src/template_docxology_public/compliance.py` | Audits a repository: root files, docs, manuscript, API docs, tests, CI, README signals, versioning; renders Markdown/JSON reports; audits a fleet directory |
| Manuscript engine | `src/template_docxology_public/manuscript.py` | Validates `docs/manuscript/`, renders Markdown/HTML/PDF, writes and verifies `render_manifest.json` |
| Version engine | `src/template_docxology_public/versioning.py` | Checks SemVer/CalVer shape and consistency across `pyproject.toml`, package, `CITATION.cff`, `CHANGELOG.md` |
| CLI | `src/template_docxology_public/cli.py` | `docxology-public-standard` subcommands |
| Thin scripts | `scripts/*.py` | Stable repository entry points used by CI and downstream repos |
| Derived docs | `docs/api/index.md` | Generated from package docstrings by `scripts/build_api_docs.py` |
| Manuscript sources | `docs/manuscript/` | Paper describing the standard, validated and rendered offline |
| Tests | `tests/` | Compliance, manuscript, versioning, CLI, and documentation link tests |

## Data flow

```text
repository files ──► compliance.audit_repo ──► report (Markdown / JSON) ──► exit 0/1
docs/manuscript/ ──► manuscript.validate ──► render ──► output/manuscript/
                                              └─► render_manifest.json ──► check
metadata files ────► versioning.check_versioning ──► version report
package docstrings ► build_api_docs ──► docs/api/index.md (checked for drift)
```

## Design choices

- **Stdlib-first.** Runtime dependency is only PyYAML (for `config.yaml` and
  `compliance_profile.yaml`). HTML rendering uses Pandoc when available and a
  deterministic built-in fallback otherwise; PDF rendering uses Pandoc +
  XeLaTeX and is skipped (recorded in the manifest) when unavailable.
- **Deterministic artifacts.** Rendering writes a `render_manifest.json` with
  SHA-256 digests and uses a fixed `SOURCE_DATE_EPOCH` for PDF metadata.
- **Fail-closed required checks.** Required checks fail the exit code; the
  recommended layer reports warnings without blocking.
- **Profile overrides.** A target repository's `compliance_profile.yaml` can
  extend or override the default required/recommended file lists without
  changing code.
- **Read-only auditing.** The checker never mutates a target repository.

## Alignment with `docxology/template`

`docxology/template` owns the rendering infrastructure, pipeline stages,
manuscript semantics, and publication export. This repository defines the
repository-level contract those artifacts live in for standalone public repos,
so the fleet can be swept and scored uniformly. See
[`guides/adopting-the-standard.md`](guides/adopting-the-standard.md) for the
migration path.
