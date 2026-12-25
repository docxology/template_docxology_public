# Verification and conformance

Conformance is checked by executable code rather than asserted in prose. The
reference implementation provides four complementary mechanisms.

## Compliance audit

`python scripts/check_compliance.py --root <repo>` audits a repository against
the default profile (or the repository's `compliance_profile.yaml`). Required
checks cover root files, documentation layout, manuscript validation, API
documentation, test files, CI workflow presence and test invocation, README
signals, and version consistency. Recommended checks report warnings for
optional metadata, release notes, manuscript rendering freshness, and CI
coverage of the manuscript. The command exits zero only when all required
checks pass; `--json` emits a structured report suitable for fleet dashboards,
and `--fleet <dir>` audits every repository checkout under a directory.

## Manuscript verification

`scripts/render_manuscript.py --root . --formats md,html` validates and renders
the manuscript. `--check` re-validates sources and confirms that the rendered
outputs on disk match the SHA-256 digests in `output/manuscript/render_manifest.json`.
A changed section, missing output, or absent manifest fails the check.

## Version verification

`scripts/check_versioning.py --root .` checks that the version is SemVer or
CalVer shaped, matches across `pyproject.toml`, the package `__version__`,
`CITATION.cff`, and the newest `CHANGELOG.md` release heading, and that
required citation fields are present.

## Test suite and continuous integration

The pytest suite exercises the compliance engine on both the conforming
reference repository and deliberately incomplete temporary repositories, tests
manuscript validation and deterministic rendering, verifies version checks,
exercises the CLI exit codes, and checks local Markdown links. The GitHub
Actions workflow runs linting, tests, version checks, API-documentation drift
checks, manuscript rendering and verification, and the compliance audit across
multiple Python versions.

## Limits

These checks establish a structural and metadata baseline. They do not replace
scientific peer review, domain-specific validation, or the full acceptance
pipeline maintained in `docxology/template`. PDF rendering is verified through
source and output digests rather than byte-identical cross-machine PDF output.
