# Versioning and releases

## Scheme

The reference package uses calendar versions (`YYYY.MM.DD`, with an optional
same-day revision). Its package version and the public standard revision are
independent. A package update does not change the standard identifier.

Docxology repositories use **Semantic Versioning** (`MAJOR.MINOR.PATCH`,
optional `-prerelease`/`+build`) or **calendar versioning** (`YYYY.MM.DD` with
optional `.N`, e.g. `2026.12.25.1`). The checker accepts either shape and
requires the same value everywhere.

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

The checker also verifies `CITATION.cff` carries `title`, `authors`, `license`,
and `repository-code`, and warns when `CHANGELOG.md` lacks an `Unreleased`
section.

## Changelog

Follow [Keep a Changelog](https://keepachangelog.com/en/1.1.0/):

```markdown
## [Unreleased]

## [2026.12.29] (planned)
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
