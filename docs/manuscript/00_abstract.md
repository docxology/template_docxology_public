# Abstract

The docxology fleet has grown into a composable collection of public and
private repositories spanning software packages, data analyses, textbooks, and
manuscripts. Growth without a shared repository contract makes repositories
hard to test, render, version, and compose. This document defines a public
repository standard for the fleet, aligned with the manuscript-rendering and
research-codebase meta-repo `docxology/template`. The standard specifies a
small set of required root metadata files, a documentation tree with dedicated
`docs/`, `docs/manuscript/`, and `docs/api/` surfaces, real tests and hosted
continuous integration, consistent software versioning, and machine-checkable
conformance. The reference implementation, `docxology/template_docxology_public`,
demonstrates every requirement and ships a conformance engine that audits a
single repository or a directory of repository checkouts. Required checks
block; recommended checks inform. The result is a uniform, reproducible baseline
for the growing docxology fleet while leaving scientific content and domain
methods to each repository.
