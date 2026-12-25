# Contributing

Thanks for helping improve the docxology public-repository standard.

## Development setup

```bash
git clone https://github.com/docxology/template_docxology_public
cd template_docxology_public
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
```

The package targets Python 3.11+ and depends only on PyYAML at runtime.

## Making a change

1. Read [`docs/repository-standard.md`](docs/repository-standard.md) and
   [`AGENTS.md`](AGENTS.md).
2. Create a focused branch from `main`.
3. Change the code, docs, tests, and `CHANGELOG.md` together. If you change the
   standard, update `docs/repository-standard.md`, `compliance_profile.yaml`,
   the checker, and its tests in the same pull request.
4. Regenerate derived artifacts instead of editing them:
   - API docs: `python scripts/build_api_docs.py --write`
   - manuscript: `python scripts/render_manuscript.py --root . --formats md,html`
5. Run the full local check set:

   ```bash
   python scripts/check_versioning.py --root .
   python scripts/build_api_docs.py --check
   python scripts/render_manuscript.py --root . --check
   python scripts/check_compliance.py --root .
   python -m pytest -q
   ```

6. Open a pull request that states the problem, the change, and the validation
   evidence (commands and results). Required CI checks must be green; do not
   bypass failing gates.

## Versioning and releases

This project uses Semantic Versioning (CalVer `YYYY.MM.DD[.N]` is also
accepted by the checker). For a release:

- update `pyproject.toml`, `src/template_docxology_public/__init__.py`,
  `CITATION.cff`, and `CHANGELOG.md` to the same version (and `STANDARD_VERSION`
  when the standard itself changes);
- add `docs/releases/vX.Y.Z.md`;
- run the full check set and commit;
- tag `vX.Y.Z` only when explicitly authorized by the maintainer.

## Code of conduct

Be precise, kind, and evidence-driven. Cite file paths and reproducible
commands in reviews and issues.
