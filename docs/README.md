# Documentation

This is the documentation front door for `template_docxology_public`, the
reference public-repository standard for the docxology fleet. Every path
required by the standard is represented here so the repository is also a
complete, runnable example.

## Start here

| Audience | Read |
| --- | --- |
| New maintainer or agent | [`guides/getting-started.md`](guides/getting-started.md) |
| Repository author bringing a repo into compliance | [`repository-standard.md`](repository-standard.md), [`guides/adopting-the-standard.md`](guides/adopting-the-standard.md) |
| Manuscript and rendering | [`guides/manuscript-rendering.md`](guides/manuscript-rendering.md), [`manuscript/README.md`](manuscript/README.md) |
| API documentation | [`guides/api-documentation.md`](guides/api-documentation.md), [`api/README.md`](api/README.md), [`api/index.md`](api/index.md) |
| Testing and CI | [`guides/testing.md`](guides/testing.md) |
| Versioning and releases | [`guides/versioning-and-releases.md`](guides/versioning-and-releases.md) |
| Verification evidence | [`verification.md`](verification.md) |
| Architecture | [`architecture.md`](architecture.md) |

## Documentation map

- [`documentation-index.md`](documentation-index.md) — full index of pages and
  generated docs.
- [`repository-standard.md`](repository-standard.md) — the normative standard
  for docxology public repositories (MUST/SHOULD requirements).
- [`architecture.md`](architecture.md) — how the package, scripts, docs,
  manuscript, and checks fit together.
- [`verification.md`](verification.md) — how conformance is verified and what
  the checks prove.
- [`guides/`](guides/) — task-oriented guides.
- [`manuscript/`](manuscript/) — the manuscript describing the standard, with
  `config.yaml`, `references.bib`, and `figures/`.
- [`api/`](api/) — API reference, including the generated `index.md`.
- [`releases/`](releases/) — release notes.

## Conventions

- Markdown files use one top-level `#` heading and sentence-case section
  headings.
- Relative links must resolve inside the repository; CI checks local links.
- Do not edit `api/index.md` by hand; regenerate with
  `python scripts/build_api_docs.py --write`.
- Documentation is licensed under Apache-2.0 with the rest of the repository.
