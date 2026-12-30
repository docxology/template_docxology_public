# Manuscript rendering

Every docxology public repository keeps its manuscript sources under
`docs/manuscript/` so the paper is versioned with the code and can be validated
and rendered offline.

## Source layout

```text
docs/manuscript/
├── README.md          build instructions
├── config.yaml        paper metadata and ordered section list
├── references.bib     BibTeX bibliography
├── 00_abstract.md     sections listed in config.yaml files
├── 01_introduction.md
├── …
└── figures/           figure assets or registry
```

Minimal `config.yaml`:

```yaml
paper:
  title: "Paper title"
  version: 0.1.0
authors:
  - name: "Author Name"
keywords: [docxology]
publication:
  journal: "Private local working manuscript"
files:
  - 00_abstract.md
  - 01_introduction.md
  - 99_references.md
```

## Validate

```bash
python scripts/render_manuscript.py --root . --validate-only
```

Validation checks the directory, README, bibliography, config mapping,
`paper.title`, `paper.version`, non-empty `authors`, ordered `files`, section
existence and non-empty content, path confinement to `docs/manuscript/`,
absence of unresolved `{{...}}` / `<<TOKEN>>` placeholders, and presence of a
`figures/` directory (recommended).

## Render

```bash
python scripts/render_manuscript.py --root . --formats md,html,pdf
```

Outputs under `output/manuscript/` (ignored by git, regenerable):

- `_combined_manuscript.md` — concatenated sections
- `manuscript.html` — standalone HTML (Pandoc when installed, built-in
  deterministic fallback otherwise)
- `manuscript.pdf` — Pandoc + XeLaTeX when both are installed; otherwise
  recorded under `skipped` in the manifest
- `render_manifest.json` — schema, title, version, SHA-256 digests of config,
  bibliography, section sources, and rendered outputs, plus renderer names

`SOURCE_DATE_EPOCH` is fixed to `2026-12-25T00:00:00Z` for reproducible PDF
metadata. HTML output is deterministic; re-running on unchanged sources
produces identical Markdown/HTML hashes.

## Verify rendered output

```bash
python scripts/render_manuscript.py --root . --check
```

`--check` validates the source documents and compares the current section list
with the manifest. It verifies SHA-256 digests for `config.yaml`,
`references.bib`, each section and each recorded output. Missing input digests,
changed inputs, missing outputs and an absent manifest fail verification.
Re-render after changes to the bibliography, metadata or section order.
The repository audit reports render freshness as a recommendation.

## Relation to `docxology/template`

`docxology/template` hydrates and renders manuscripts through its pipeline
(`projects/<qualified-name>/manuscript/`), validates figures and provenance, and
exports standalone public repositories. This standard defines the standalone
repository layout: `docs/manuscript/` replaces the private working source tree
for public repos, keeps the same `config.yaml` metadata concepts, and requires
a deterministic render manifest. Repositories still using the template
pipeline SHOULD mirror their final manuscript into `docs/manuscript/` when
publishing a standalone public repository.

## Rules

- Do not hand-edit rendered files; fix sources and re-render.
- Do not leave result placeholders unresolved.
- Keep `paper.version` current with the repository's versioning policy.
- Do not publish rendered output from private repositories.
