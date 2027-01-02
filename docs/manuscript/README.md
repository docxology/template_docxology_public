# Manuscript — `template_docxology_public` standard

This directory contains the manuscript describing the docxology
public-repository standard. It is the canonical manuscript source location for
this standalone public repository and follows the contract in
[`../repository-standard.md`](../repository-standard.md) Section 4.

## Build

```bash
python scripts/render_manuscript.py --root . --formats md,html,pdf
python scripts/render_manuscript.py --root . --check
```

Use `--formats` with a comma-separated list of `md`, `html`, and `pdf`.
An unknown format causes a usage error before any output is written.

Outputs go to `output/manuscript/` (ignored by git):

- `_combined_manuscript.md`
- `manuscript.html`
- `manuscript.pdf` (when Pandoc and XeLaTeX are installed)
- `render_manifest.json` (SHA-256 digests of sources and outputs)

## Sources

| File | Section |
| --- | --- |
| `00_abstract.md` | Abstract |
| `01_introduction.md` | Introduction |
| `02_standard.md` | The public-repository standard |
| `03_verification.md` | Verification and conformance |
| `04_adoption.md` | Fleet adoption |
| `99_references.md` | References |

`config.yaml` holds paper metadata and the ordered `files` list;
`references.bib` holds the bibliography. `figures/` is reserved for figure
assets or a figure registry. Do not hand-edit rendered outputs; fix sources and
re-render.
