# Verification

This page records what is verified in this repository and how to reproduce it.
Run these commands from the repository root after installing development
dependencies with `python -m pip install -e ".[dev]"`.

## Commands and what they prove

| Command | Proves |
| --- | --- |
| `python -m pytest -q` | Unit and integration tests for compliance, manuscript validation/rendering, versioning, CLI, and documentation links |
| `python scripts/check_versioning.py --root .` | The declared version matches the package, changelog and applicable citation rule |
| `python scripts/build_api_docs.py --check` | `docs/api/index.md` exactly matches the generator output (no hand edits) |
| `python scripts/render_manuscript.py --root . --formats md,html` | `docs/manuscript/` validates and renders deterministically without PDF tooling |
| `python scripts/render_manuscript.py --root . --check` | Section names match the config, and section, bibliography, config and output digests match `output/manuscript/render_manifest.json` |
| `python scripts/check_compliance.py --root .` | All required checks of the docxology public-repository standard pass; recommended warnings are listed |
| `ruff check src scripts tests` | Static lint checks pass (CI) |

`./run.sh all` runs the non-lint subset in sequence.

## Historical citation checks

`python -m pytest -q tests/test_export_citation.py` builds temporary release
records from real files. It verifies the dated historical citation, rejects a
development version substituted into that record, and checks missing, malformed
and contradictory evidence. It also exercises ordinary and first-release
repositories without contacting a publication service.

## Expected results (v2026.12.30)

- `check_versioning`: `ok=True`, version `2026.12.30`.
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

## Adoption and release checks

Run `python -m pytest -q tests/test_adopt.py tests/test_export_citation.py tests/test_manuscript.py`
to exercise provisional metadata, private license links, interrupted or unsafe
adoption paths, release evidence and manifest coverage. The renderer always
produces combined Markdown. The manifest must also identify each requested
HTML and PDF file or record an unavailable PDF renderer. A skipped PDF
does not establish successful PDF rendering.
