# Getting started

## Install for development

```bash
git clone https://github.com/docxology/template_docxology_public
cd template_docxology_public
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
```

Requires Python 3.11 or newer. Runtime dependency: `PyYAML`.

## Run the checks

```bash
./run.sh all
```

or individually:

```bash
python scripts/check_versioning.py --root .
python scripts/build_api_docs.py --check
python scripts/render_manuscript.py --root . --formats md,html
python scripts/render_manuscript.py --root . --check
python scripts/check_compliance.py --root .
python -m pytest -q
```

## Audit another repository

Set `repo_root` to the path of the checkout you want to audit.

```bash
repo_root="/path/to/your checkout"
python scripts/check_compliance.py --root "$repo_root"
python scripts/check_compliance.py --root "$repo_root" --json
```

The Markdown report lists required failures and recommended warnings. The JSON
report is machine-readable and includes per-section counts.

## Make your first change

1. Read [`../repository-standard.md`](../repository-standard.md) and
   [`../../AGENTS.md`](../../AGENTS.md).
2. Edit code, docs, tests, and `CHANGELOG.md` together.
3. Regenerate derived files (`scripts/build_api_docs.py --write`,
   `scripts/render_manuscript.py`).
4. Re-run the checks above before opening a pull request.

## Where things live

- `src/template_docxology_public/` — checker, manuscript, and versioning logic.
- `scripts/` — thin entry points for CI and downstream repos.
- `docs/` — standard, guides, manuscript, API reference, release notes.
- `tests/` — pytest suite.
