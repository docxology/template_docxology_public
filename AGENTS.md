# AGENTS.md — template_docxology_public

Working rules for human and AI contributors, and a model for other docxology
public repositories.

## Purpose

This repository is the reference implementation of the docxology
public-repository standard. It is aligned with `docxology/template` (the
manuscript-rendering and codebase meta-repo). Changes here are normative for the
fleet, so keep the written standard (`docs/repository-standard.md`), the
checker (`src/template_docxology_public/compliance.py`), the profile
(`compliance_profile.yaml`), and the tests in sync.

## Ground rules

1. **Never hand-edit generated files.** `docs/api/index.md` is produced by
   `scripts/build_api_docs.py --write`; rendered output under `output/` is
   produced by `scripts/render_manuscript.py`. Change the producer and
   regenerate.
2. **Docs are part of the product.** Every behavior change updates the
   relevant `docs/` page and, when the standard changes, the manuscript
   (`docs/manuscript/`) and `CHANGELOG.md`.
3. **Version consistency is mandatory.** A user-visible change updates the
   version in `pyproject.toml`, `src/template_docxology_public/__init__.py`,
   `CITATION.cff`, and the newest released `CHANGELOG.md` heading together.
   Keep an `## [Unreleased]` section in `CHANGELOG.md`.
4. **No fabricated evidence.** Conformance claims must be reproducible with the
   scripts in this repo; record exact commands in `docs/verification.md`.
5. **No force-push, no moving tags, no secrets.** Keep credentials out of
   tracked files and logs.
6. **Tests are real.** Tests exercise real files and crafted temporary
   repositories — no mocks of the checker's own behavior.
7. **Manuscript integrity.** `docs/manuscript/config.yaml` lists every section
   under `files`; no result-bearing placeholders (`{{...}}`, `<<...>>`) may
   remain. Render and verify with `scripts/render_manuscript.py`.
8. **Public/private distinction.** Public repositories follow this standard in
   full. Private repositories follow the same layout and checks but disable
   publication steps and never publish rendered output or private sources.

## Checks before proposing a change

```bash
python scripts/check_versioning.py --root .
python scripts/build_api_docs.py --check
python scripts/render_manuscript.py --root . --formats md,html
python scripts/render_manuscript.py --root . --check
python scripts/check_compliance.py --root .
python -m pytest -q
```

All required checks must pass on the exact candidate commit.
