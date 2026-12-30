# Verification and conformance

The render manifest must include the combined Markdown file and every
requested HTML or PDF output, except an explicitly skipped PDF. Verification
checks the exact file set and the digest of each output.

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
and `--fleet <dir>` audits the immediate child repositories. A missing directory
or a directory without repositories produces an error.

## Manuscript verification

`scripts/render_manuscript.py --root . --formats md,html` validates and renders
the manuscript. `--check` compares the configured sections with the manifest
and verifies the SHA-256 digests of the configuration, bibliography, sections
and rendered outputs in `output/manuscript/render_manifest.json`. A stale input,
missing output or absent manifest fails the check.

## Version verification

`scripts/check_versioning.py --root .` checks that the version is SemVer or
CalVer shaped, matches across `pyproject.toml`, the package `__version__`,
and a numbered `CHANGELOG.md` heading. The check also requires the citation
fields. For unreleased Template exports with a prior release it verifies
the pinned historical citation. Other repositories must use the package
version in the citation.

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
