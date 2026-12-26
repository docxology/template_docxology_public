# Adopting the standard in a docxology repository

Use this checklist to bring an existing docxology public repository into
compliance with the public-repository standard, aligned with
`docxology/template`.

## 0. Optional additive adopter

For existing repositories, the adopter creates only missing standard files
(docs tree, manuscript skeleton, API docs, metadata, tests/CI baseline) and
never overwrites existing files:

```bash
python scripts/adopt_standard.py --root /Volumes/GitVault/Username/docxology/Public/<repo>          # dry-run plan
python scripts/adopt_standard.py --root /Volumes/GitVault/Username/docxology/Public/<repo> --write  # apply
```

Generated prose is a factual starting point derived from repository metadata;
replace placeholders with repository-specific content and validate with the
repository's gates and the compliance checker below.

## 1. Audit first

```bash
python scripts/check_compliance.py --root /Volumes/GitVault/Username/docxology/Public/<repo>
```

The report lists required failures (must fix) and recommended warnings. Use
`--json` to consume the result in scripts or open one issue per failing
category with evidence.

## 2. Add missing root files

- `README.md` — front door mentioning `docs/`, tests, license, and citation.
- `LICENSE` — Apache-2.0 unless the repository declares otherwise.
- `CITATION.cff` — valid CFF 1.2.0 with `version` matching the package.
- `CHANGELOG.md` — Keep a Changelog, newest released heading = package version,
  keep `Unreleased`.
- `AGENTS.md` — working rules for human and AI contributors.
- `CONTRIBUTING.md` — setup, contribution workflow, checks, release steps.
- `pyproject.toml` — declares `[project].version` and dependencies.
- Recommended: `codemeta.json`, `compliance_profile.yaml`, `run.sh`.

## 3. Build the `docs/` tree

Add or adapt:

```text
docs/
├── README.md                  documentation front door
├── documentation-index.md     full index
├── repository-standard.md     standard the repo abides by
├── verification.md            exact commands and evidence
├── guides/                    at least two task guides
├── manuscript/                README.md, config.yaml, references.bib, sections, figures/
├── api/                       README.md + generated index.md
└── releases/                  release notes (recommended)
```

If the repository already has a `manuscript/` or template project
`projects/<name>/manuscript/`, mirror the standalone manuscript sources into
`docs/manuscript/` with a valid `config.yaml` (`paper.title`, `paper.version`,
`authors`, `keywords`, `publication`, `files`) and keep rendered output out of
git history via `output/`.

## 4. Add or adapt the check scripts

Copy the four thin scripts (`check_compliance.py`, `check_versioning.py`,
`render_manuscript.py`, `build_api_docs.py`) or adapt the equivalents to the
repository's layout and language. Requirements:

- version check across metadata files;
- API docs check (`--check` fails on drift);
- manuscript validate/render/check with a deterministic manifest;
- compliance check with required vs recommended layers and JSON output.

## 5. Tests and CI

- Ensure `tests/` contains real tests exercising core behavior and generated
  file drift.
- Add a CI workflow (`.github/workflows/ci.yml`) running lint, tests, version
  check, API docs check, manuscript validation/rendering, and the compliance
  check.

## 6. Verify and record

```bash
python scripts/check_versioning.py --root .
python scripts/build_api_docs.py --check
python scripts/render_manuscript.py --root . --formats md,html
python scripts/render_manuscript.py --root . --check
python scripts/check_compliance.py --root .
python -m pytest -q
```

Record the exact commands and results in `docs/verification.md`, then open a
focused pull request. Private repositories follow the same tree and checks but
skip publication steps.

## Fleet sweep usage

For fleet-wide discovery, sweep agents inspect batches of repositories and file
issues tagged `[critical]`, `[major]`, `[medium]`, `[minor]`, or `[ambitious]`
with file/command evidence. File one issue per actionable finding, referencing
the relevant section of `docs/repository-standard.md`.
