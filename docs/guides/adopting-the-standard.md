# Adopting the standard in a docxology repository

Use this checklist to bring an existing docxology public repository into
compliance with the public-repository standard, aligned with
`docxology/template`.

## 0. Optional additive adopter

For existing repositories, the adopter creates only missing standard files
(docs tree, manuscript skeleton, API docs, metadata, tests/CI baseline) and
never overwrites existing files:

```bash
python scripts/adopt_standard.py --root ../repositories/example          # dry-run plan
python scripts/adopt_standard.py --root ../repositories/example --write  # apply
```

Select an existing repository directory and review the plan first. The
adopter checks the entire destination list before writing. It refuses symbolic
links in destination paths and a conflicting manuscript visibility. On a
system with directory descriptor support, it creates files exclusively, so
a competing writer cannot lose an existing file. If a concurrent change or
I/O error interrupts adoption, review any files already created and plan again.

The public default for an unversioned project is the UTC calendar date
(`YYYY.MM.DD`). Supply `--version` for a reproducible plan across midnight.
Otherwise the adopter first checks Python metadata, Node metadata, package
source and the existing citation. Review older citations before using them
for development. New notes are marked planned. The adopter leaves release
and creation dates unset. If the public license differs from this checkout’s
Apache text, supply a citation with the correct license before adoption.

Supply custom public terms in the target repository’s own `LICENSE`.
Only the distributed Apache text can be installed as a public default.
If a repository lacks `LICENSE`, inspect its existing metadata first. The
adopter stops when a declared citation or CodeMeta license contradicts the
proposed terms. For a private project with an existing manuscript, explicitly
set `publication.visibility` to `private` before generating the citation.

Run the script from a checkout of this template. The adopter reads
`docs/repository-standard.md`, `compliance_profile.yaml`, and the default public
`LICENSE` from that checkout, regardless of the target directory. To use another
complete checkout, or to call the adopter from a non-editable installation,
set `DOCXOLOGY_STANDARD_ROOT` to the directory containing those files. A missing
or empty required asset stops the plan before any target files are written.

Pass `--private` for a private repository. The adopter also recognizes a
`Private` directory in the target path. New private repositories receive an
all-rights-reserved notice. Their CFF `license-url` and CodeMeta `license` both
point to that notice. Public defaults remain Apache-2.0. Review existing
metadata separately because the adopter preserves it. If an older version
wrote only the Apache license heading, replace it with the intended full terms.

Generated prose is a factual starting point derived from repository metadata;
replace placeholders with repository-specific content and validate with the
repository's gates and the compliance checker below.

## 1. Audit first

```bash
python scripts/check_compliance.py --root ../repositories/example
```

The report lists required failures (must fix) and recommended warnings. Use
`--json` to consume the result in scripts or open one issue per failing
category with evidence.

## 2. Add missing root files

- `README.md` — front door mentioning `docs/`, tests, license, and citation.
- `LICENSE` — Apache-2.0 unless the repository declares otherwise.
- `CITATION.cff` — use CFF 1.2.0 and the package version unless the
  [historical release rule](versioning-and-releases.md#unreleased-template-exports) applies.
- `CHANGELOG.md` — keep `Unreleased` and a numbered heading for the package.
  Identify planned versions separately from published releases.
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

`python scripts/check_compliance.py --fleet ../repositories` checks immediate
children with a `.git` entry or both `README.md` and `pyproject.toml`. Both the
script and `docxology-public-standard audit --fleet` send a diagnostic to
standard error and return 2 for an invalid directory or no matching children.
A completed audit returns 1 for required failures and 0 otherwise.

For fleet-wide discovery, sweep agents inspect batches of repositories and file
issues tagged `[critical]`, `[major]`, `[medium]`, `[minor]`, or `[ambitious]`
with file/command evidence. File one issue per actionable finding, referencing
the relevant section of `docs/repository-standard.md`.
