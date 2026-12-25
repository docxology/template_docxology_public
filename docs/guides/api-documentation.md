# API documentation

Every docxology public repository keeps an API reference under `docs/api/`.

## Files

- `docs/api/README.md` (required) — explains what the API documentation
  covers and how it is generated.
- `docs/api/index.md` (recommended) — generated API reference listing modules,
  public functions, signatures, and summaries.

## Generate

```bash
python scripts/build_api_docs.py --write
```

The generator scans `src/template_docxology_public/` and imports each module,
then emits a deterministic Markdown table for public functions defined in that
module (`name`, `signature`, first line of docstring). The package version and
standard version appear at the top.

## Verify

```bash
python scripts/build_api_docs.py --check
```

`--check` fails when `docs/api/index.md` differs from generator output. Never
edit `docs/api/index.md` by hand; change docstrings or the generator and rerun
`--write`.

## Conventions for docxology repositories

- Public functions and classes have docstrings with a one-line summary followed
  by details when needed.
- Document entry points in `README.md` and link to `docs/api/`.
- Generated API docs are committed for public repositories so readers on GitHub
  can browse them without running a build.
- For non-Python stacks, replace the generator with the language's documented
  doc tool and keep `docs/api/README.md` + a reproducible check command.
- Keep examples in docs runnable or clearly marked as illustrative.
