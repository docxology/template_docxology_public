# Testing

## Layout

```text
tests/
├── test_compliance.py     audit engine, profile overrides, fleet audit, reports
├── test_manuscript.py     validation, rendering, manifest checks
├── test_versioning.py     SemVer/CalVer consistency and CITATION/CITATION fields
├── test_cli.py            CLI exit codes and JSON output
└── test_docs.py           local Markdown links and documentation index coverage
```

Tests use real files and crafted temporary repositories (`tmp_path`). The
conformance-critical paths are never mocked: a failing repository is constructed
by writing real incomplete files.

## Run

```bash
python -m pytest -q
```

With coverage (optional):

```bash
python -m pip install pytest-cov
python -m pytest --cov=template_docxology_public --cov-report=term-missing
```

## CI

`.github/workflows/ci.yml` runs on Python 3.11, 3.12, and 3.13:

1. `ruff check src scripts tests`
2. `python -m pytest -q`
3. `python scripts/check_versioning.py --root .`
4. `python scripts/build_api_docs.py --check`
5. `python scripts/render_manuscript.py --root . --formats md,html` and `--check`
6. `python scripts/check_compliance.py --root .`

Required checks must be green on the exact candidate commit; do not bypass
failing gates. PDF rendering is optional in CI because XeLaTeX is not installed
on the default runner; local and maintainer releases render PDF when available.

## Expectation for docxology repos

- At least one real test file under `tests/` (or documented equivalent).
- Deterministic tests that do not require network access or credentials.
- Tests cover the repository's core claims and guard against generated-file
  drift (API docs, manuscript manifests).
- Record exact test commands and results in `docs/verification.md`.
