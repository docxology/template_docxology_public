# template_docxology_public

**Reference public-repository standard for the docxology fleet.**

This repository illustrates what every public `docxology/*` repository should
abide by — the smallest complete example of the layout, documentation,
manuscript sources, API reference, test suite, software versioning, CI, and
conformance checks expected across the growing and composable docxology fleet.
It is aligned with the [docxology/template](https://github.com/docxology/template)
manuscript-rendering and research-codebase meta-repo and is itself a working,
tested exemplar.

- **Version:** 2027.01.02 (see [`CHANGELOG.md`](CHANGELOG.md) and [`CITATION.cff`](CITATION.cff))
- **License:** Apache-2.0 (see [`LICENSE`](LICENSE))
- **Standard:** `docxology-public-repository-standard` 0.1.0
- **Citation:** [`CITATION.cff`](CITATION.cff)

## What compliance gives the fleet

| Expectation | How this reference demonstrates it |
| --- | --- |
| One obvious documentation front door | [`docs/README.md`](docs/README.md) + [`docs/documentation-index.md`](docs/documentation-index.md) |
| A written, testable public standard | [`docs/repository-standard.md`](docs/repository-standard.md) |
| Real manuscript sources and valid rendering | [`docs/manuscript/`](docs/manuscript/README.md) validated and rendered by [`scripts/render_manuscript.py`](scripts/render_manuscript.py) |
| An API reference | [`docs/api/README.md`](docs/api/README.md) + generated [`docs/api/index.md`](docs/api/index.md) |
| A test suite and hosted CI | [`tests/`](tests/) and [`.github/workflows/ci.yml`](.github/workflows/ci.yml) |
| Consistent software versioning | [`scripts/check_versioning.py`](scripts/check_versioning.py) across `pyproject.toml`, package, `CITATION.cff`, `CHANGELOG.md` |
| Machine-checkable conformance | [`scripts/check_compliance.py`](scripts/check_compliance.py) and [`compliance_profile.yaml`](compliance_profile.yaml) |
| Verification evidence | [`docs/verification.md`](docs/verification.md) |

## Quick start

```bash
python -m venv .venv && . .venv/bin/activate
python -m pip install -e ".[dev]"

python scripts/check_versioning.py --root .
python scripts/build_api_docs.py --check
python scripts/render_manuscript.py --root . --formats md,html
python scripts/render_manuscript.py --root . --check
python scripts/check_compliance.py --root .
python -m pytest -q
```

Or use the convenience wrapper: `./run.sh all`.

## Repository layout

```text
.
├── README.md                 front door with docs, tests, license, citation signals
├── LICENSE                   Apache-2.0
├── CITATION.cff              CFF 1.2.0 metadata, version 2027.01.02
├── CHANGELOG.md              Keep a Changelog + CalVer
├── AGENTS.md                 working rules for human and AI contributors
├── CONTRIBUTING.md           contribution and review expectations
├── pyproject.toml            build metadata, dependencies, pytest/ruff config
├── compliance_profile.yaml   declarative profile consumed by the checker
├── run.sh                    convenience entry point
├── .github/workflows/ci.yml  lint, tests, version, API docs, manuscript, compliance
├── src/template_docxology_public/
│   ├── compliance.py         audit engine for the public-repository standard
│   ├── manuscript.py         manuscript validator, renderer, manifest verifier
│   ├── versioning.py         version consistency checks
│   └── cli.py                docxology-public-standard CLI
├── scripts/                  thin CLI wrappers
├── docs/
│   ├── README.md             documentation front door
│   ├── documentation-index.md
│   ├── repository-standard.md   the normative MUST/SHOULD standard
│   ├── architecture.md
│   ├── verification.md
│   ├── guides/               getting started, rendering, API docs, testing, versioning, adoption
│   ├── manuscript/           docs/manuscript/ sources, config, bibliography, figures
│   ├── api/                  docs/api/ README + generated index
│   └── releases/             release notes (v0.1.0)
└── tests/                    pytest suite for compliance, manuscript, versioning, CLI, links
```

## Using the conformance checker on another docxology repository

```bash
# JSON report
python scripts/check_compliance.py --root ../repositories/example --json

# Fleet-style audit over repository checkouts directly under a directory
python scripts/check_compliance.py --fleet ../repositories
```

The checker reads the target repository's `compliance_profile.yaml` when
present and otherwise applies the default profile from
[`docs/repository-standard.md`](docs/repository-standard.md). Exit code 0 means
every **required** check passed. Recommended checks are reported as warnings.
A missing fleet directory or a directory without repositories exits with code 2.

## Relationship to `docxology/template`

`docxology/template` is the manuscript-rendering and research-codebase
meta-repo. This repository extracts the repository-level expectations into a
small, independently testable reference:

- `docs/manuscript/` is the canonical manuscript source location for standalone
  public repositories; its `config.yaml` mirrors the metadata the template's
  rendering pipeline expects (`paper.title`, `paper.version`, `authors`,
  `keywords`, `publication`, `files`).
- Rendered output belongs under `output/` (ignored, regenerable) and is
  described by a deterministic `render_manifest.json` rather than hand-edited.
- The docs, API, test, CI, versioning, and citation contract here can be
  checked on every repository in the fleet with one command.

## Versioning

This package uses [calendar versioning](https://calver.org/) (`YYYY.MM.DD[.N]`).
The checker continues to support historical SemVer metadata. The
version is declared consistently in `pyproject.toml`, the package `__version__`,
`CITATION.cff`, and the newest numbered `CHANGELOG.md` heading.
An unreleased Template export with a recorded prior release must preserve
[the published citation](docs/guides/versioning-and-releases.md#unreleased-template-exports).

## License and citation

Apache-2.0. Cite this repository using [`CITATION.cff`](CITATION.cff); see
[`docs/guides/versioning-and-releases.md`](docs/guides/versioning-and-releases.md)
for the release process.
