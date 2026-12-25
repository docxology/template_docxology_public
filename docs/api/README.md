# API reference

`template_docxology_public` exposes a small Python package and four script
entry points. This directory holds the API documentation required by the
repository standard.

- [`index.md`](index.md) — generated API reference for
  `template_docxology_public` (modules, public functions, signatures,
  summaries). **Do not edit by hand.**
- `../src/template_docxology_public/` — implementation.

## Package

| Module | Purpose |
| --- | --- |
| `template_docxology_public.compliance` | `audit_repo`, `audit_fleet`, `format_markdown`, `json_dump`, `load_profile` |
| `template_docxology_public.manuscript` | `validate_manuscript`, `render_manuscript`, `check_manuscript`, `load_config` |
| `template_docxology_public.versioning` | `check_versioning`, `pyproject_version`, `citation_version`, `package_version`, `changelog_versions` |
| `template_docxology_public.cli` | `main` (`docxology-public-standard` console script) |

## Scripts

| Script | Purpose |
| --- | --- |
| `scripts/check_compliance.py` | Audit a repository or fleet directory (`--root`, `--fleet`, `--json`) |
| `scripts/render_manuscript.py` | Validate/render/check `docs/manuscript/` (`--validate-only`, `--formats`, `--check`) |
| `scripts/check_versioning.py` | Verify version consistency across metadata files |
| `scripts/build_api_docs.py` | Write or verify (`--check`) `docs/api/index.md` |

## Regenerate

```bash
python scripts/build_api_docs.py --write
python scripts/build_api_docs.py --check
```
