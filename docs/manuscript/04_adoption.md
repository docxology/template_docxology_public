# Fleet adoption

Adoption proceeds in three layers: discover, fix, and standardize.

## Discover

Sweep agents inspect batches of docxology repositories in read-only mode and
file evidence-backed issues. Each issue title carries a severity prefix —
`[critical]`, `[major]`, `[medium]`, `[minor]`, or `[ambitious]` — and each body
states the problem, exact file or command evidence, acceptance criteria, and
the relevant section of the standard. Recurring gaps are consolidated into a
single meta-issue against `docxology/template` rather than duplicated across
every repository.

## Fix

Repositories adopt missing root metadata, documentation pages, manuscript
sources, API references, tests, CI workflows, and version alignment. Each fix
lands through a focused pull request validated by the repository's own gates and
the shared conformance check. Generated files are regenerated from their
producers rather than edited by hand.

## Standardize

Once a repository passes the required checks, it is legible to fleet tooling:
the checker can score it, the template pipeline can locate its manuscript, and
readers can find its documentation, API, changelog, and citation metadata in
predictable places. The conformance report is machine-readable, enabling
dashboards and regression tracking as the fleet grows.

## Development versions and files

Adoption uses a calendar date for a new public project that has no version.
It records a development plan and leaves publication dates unset. A repository
with different public terms needs its own citation before adoption. The
adopter checks destination paths before writing and creates files exclusively.

## Private repositories

Private repositories follow the same layout and checks so they can be promoted
or mirrored later. Publication steps (public releases, DOIs, alphaXiv posting,
and rendered-output publication) are disabled while a repository remains
private. When the adopter creates a private license notice, it links the
citation and CodeMeta records to that notice. The public default is Apache-2.0.
