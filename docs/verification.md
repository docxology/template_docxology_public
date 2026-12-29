# Verification

This page records what is verified in this repository and how to reproduce it.
Run these commands from the repository root after installing development
dependencies with `python -m pip install -e ".[dev]"`.

## Commands and what they prove

| Command | Proves |
| --- | --- |
| `python -m pytest -q` | Unit and integration tests for compliance, manuscript validation/rendering, versioning, CLI, and documentation links |
| `python scripts/check_versioning.py --root .` | Version is SemVer/CalVer and consistent across `pyproject.toml`, `template_docxology_public.__version__`, `CITATION.cff`, and the newest numbered `CHANGELOG.md` heading |
| `python scripts/build_api_docs.py --check` | `docs/api/index.md` exactly matches the generator output (no hand edits) |
| `python scripts/render_manuscript.py --root . --formats md,html` | `docs/manuscript/` validates and renders deterministically without PDF tooling |
| `python scripts/render_manuscript.py --root . --check` | Rendered manuscript outputs exist and match the SHA-256 digests in `output/manuscript/render_manifest.json` |
| `python scripts/check_compliance.py --root .` | All required checks of the docxology public-repository standard pass; recommended warnings are listed |
| `ruff check src scripts tests` | Static lint checks pass (CI) |

`./run.sh all` runs the non-lint subset in sequence.

## Expected results (v2026.12.29)

- `check_versioning`: `ok=True`, version `2026.12.29`.
- `build_api_docs --check`: `docs/api/index.md is current`.
- `render_manuscript`: writes `_combined_manuscript.md`, `manuscript.html`,
  and `render_manifest.json`. Request `--formats md,html,pdf` for a PDF and
  verify that Pandoc and XeLaTeX produced `manuscript.pdf`.
- `check_compliance`: required checks all pass (recommended warnings permitted
  only if a SHOULD file is intentionally absent).
- `pytest`: all tests pass.

## What is not claimed

- Rendering reproducibility of PDFs is checked per source manifest, not by
  byte-identical PDF output across machines (PDF engines embed tool metadata;
  `SOURCE_DATE_EPOCH` is fixed to reduce variation).
- The compliance checker inspects structure and declared metadata; it does not
  independently verify scientific claims inside a repository's manuscript.
- Conformance to this standard is a repository-hygiene baseline, not a
  substitute for a repository's own scientific review or `docxology/template`
  full acceptance runs.
