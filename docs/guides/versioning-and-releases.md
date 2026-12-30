# Versioning and releases

## Scheme

The reference package uses calendar versions (`YYYY.MM.DD`, with an optional
same-day revision). Its package version and the public standard revision are
independent. A package update does not change the standard identifier.

Docxology repositories use **Semantic Versioning** (`MAJOR.MINOR.PATCH`,
optional `-prerelease`/`+build`) or **calendar versioning** (`YYYY.MM.DD` with
optional `.N`, e.g. `2026.12.25.1`). The checker accepts either shape and
requires the same value everywhere by default.

## Single source of truth

| Location | Field |
| --- | --- |
| `pyproject.toml` | `[project].version` |
| `src/<package>/__init__.py` | `__version__` |
| `CITATION.cff` | `version:` |
| `CHANGELOG.md` | newest numbered heading, including a planned version |

Check consistency:

```bash
python scripts/check_versioning.py --root .
```

The checker also verifies that a public `CITATION.cff` carries `title`, `authors`,
`license`, and `repository-code`. For a manuscript with `publication.visibility`
set to `private`, a `license-url` can identify the repository's own terms.
The checker warns when `CHANGELOG.md` lacks an `Unreleased` section.

## Unreleased Template exports

Cite the previous release while a new version is in development. For
example, a project preparing `1.3.0` after publishing `1.2.3` should keep the
citation for `1.2.3` and its verified release date. Replacing that version
with `1.3.0` fails the historical check even though the package uses `1.3.0`.

This rule applies only to Template exports with publication records and
`publication.release_status: unreleased` plus a recorded
`publication.last_published_version` in `docs/manuscript/config.yaml`.
An unpublished first release must leave the citation undated. A first
release without that history and an ordinary repository use the default
version rule. The destination `docxology/template-pitch-deck` uses the
Template project name `template_pitch_deck`. Other destinations must match
the exported project name exactly. An explicit Template publisher with this release history still
requires both manifests if they disappear. Either recognizable export record
also requires the manuscript configuration. Deleting that evidence cannot make
a development version on an old citation pass. The checker requires the
following evidence.

1. The package version matches `paper.version` and `publication.intended_version`.
   The distinct `last_published_version` matches both the citation and
   `.zenodo.json`. The citation carries a valid release date.
2. `.template-export.json` (schema 2) and `.template-publication-tree.json`
   (schema `template-publication-tree/1`) each pin the SHA-256 of the exact
   `CITATION.cff` and `.zenodo.json` bytes. The publication tree also pins
   the export record. Preserve these files byte for byte.
3. The exported project and source path identify the same docxology Template
   project as the publication destination, manuscript GitHub repository and
   repository URL, and the CFF `repository-code`.
4. The CFF DOI, manuscript concept DOI and Zenodo `isVersionOf` relation
   identify the same Zenodo concept.

These checks compare local records. A valid calendar date can still be the
date of a metadata refresh. Compare the release tag and the version DOI
deposit before restoring a citation. If either contradicts the pinned
metadata, resolve the conflict with the publisher before changing the export.
A passing check does not confirm the historical date or publisher identity.

## Changelog

Follow [Keep a Changelog](https://keepachangelog.com/en/1.1.0/):

```markdown
## [Unreleased]

## [2026.12.30] (planned)
### Added
- …
### Fixed
- …
```

Use the package version for the newest numbered heading. Keep
`Unreleased` for changes that have no version yet. Replace the planned
marker with the release date only when the version ships.

## Release checklist

1. Update code, docs, manuscript, and tests.
2. Regenerate derived files (`scripts/build_api_docs.py --write`,
   `scripts/render_manuscript.py`).
3. Update the version in all four locations above and add the changelog entry.
4. Add `docs/releases/v<version>.md` with release highlights and verification
   evidence.
5. Run the full check set locally and ensure CI is green on the exact commit.
6. Only with maintainer authorization: create GitHub release, Zenodo archive,
   or alphaXiv post; never move or delete an existing tag or DOI. Private
   repositories do not publish.

## CITATION.cff

Keep accurate metadata: title, type, authors (with ORCID when known),
repository-code, url, license, version, and keywords. Add `date-released`
when this version ships. Never
insert a DOI that has not been issued.
