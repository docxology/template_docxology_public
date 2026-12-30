# The public-repository standard

The standard separates required (MUST) surfaces from recommended (SHOULD)
surfaces. Required surfaces form the baseline contract checked by
`scripts/check_compliance.py`; recommended surfaces improve maturity and are
reported as warnings.

## Root metadata

Every public repository MUST include `README.md`, `LICENSE`, `CITATION.cff`,
`CHANGELOG.md`, `AGENTS.md`, `CONTRIBUTING.md`, and `pyproject.toml`. The
README MUST point readers to documentation, tests, license, and citation.
`CITATION.cff` follows CFF 1.2.0 and carries accurate title, authors, license,
repository code, and version. `CHANGELOG.md` follows Keep a Changelog and keeps
a numbered heading for the package version. Recommended files
include `codemeta.json`, `compliance_profile.yaml`, and `run.sh`.

## Documentation tree

Documentation lives under `docs/`. Required pages are `docs/README.md`,
`docs/documentation-index.md`, `docs/repository-standard.md`,
`docs/verification.md`, at least two task guides under `docs/guides/`, an API
directory under `docs/api/`, and manuscript sources under `docs/manuscript/`.
Release notes under `docs/releases/` and a short architecture page are
recommended. Relative links should resolve inside the repository.

## Manuscript contract

Keep manuscript sources under `docs/manuscript/`:
`README.md`, `config.yaml`, `references.bib`, and every Markdown section listed
in `config.yaml`. The configuration declares `paper.title`, `paper.version`,
authors, keywords, publication metadata, and the ordered `files` list. Every
listed section must exist, be non-empty, stay inside the manuscript directory,
and contain no unresolved result placeholders. Rendering produces Markdown,
HTML, and (when Pandoc and XeLaTeX are installed) PDF under `output/manuscript/`
together with a deterministic `render_manifest.json` recording SHA-256 digests
of sources, bibliography, configuration, and outputs. Rendered files are never
hand-edited and private repositories never publish them.

## API documentation

Every repository provides `docs/api/README.md` explaining its API reference,
and should provide a generated `docs/api/index.md`. The generator is
reproducible: a `--check` mode fails whenever committed API documentation drifts
from generator output.

## Tests and continuous integration

Repositories MUST contain at least one real test file under `tests/` and a
GitHub Actions workflow under `.github/workflows/` that runs the test suite.
The workflow should also verify version consistency, API documentation
freshness, manuscript validation and rendering, and the compliance audit
itself. Tests rely on real files or crafted temporary fixtures rather than
mocks of conformance-critical behavior.

## Versioning

Repositories declare a semantic or calendar version in `pyproject.toml`,
the package and the changelog. The citation normally uses that same version.
An unreleased Template export with a prior publication must preserve the
published citation and date. Its publication records must verify the citation
and Zenodo file hashes, the repository and the concept DOI. The intended
manuscript version must still match the package. Tags and DOI records remain
immutable. Releases require maintainer authorization.

## Relationship to the template meta-repo

`docxology/template` owns rendering infrastructure, manuscript semantics, and
publication export. The public-repository standard defines the uniform
repository surface those components expect: valid `docs/manuscript/` sources,
generated documentation, tests, and consistent metadata. A repository that
satisfies the standard is legible to the template pipeline, fleet audits, and
human readers without repository-specific setup.
