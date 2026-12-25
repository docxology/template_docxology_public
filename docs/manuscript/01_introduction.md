# Introduction

Research software and scholarly manuscripts are most reusable when their
repository layout is predictable. The FAIR principles articulate findability,
accessibility, interoperability, and reusability for data and metadata
(Wilkinson et al., 2016), and software citation principles call for explicit,
consistent version and authorship metadata (Smith et al., 2016). In practice,
fleet-scale research ecosystems need more than good intentions: they need a
written contract and an executable check.

`docxology/template` provides the rendering infrastructure, pipeline stages,
and publication tooling for reproducible generative research. Repositories
derived from or composing with the template vary widely — some are Python
packages, some are data analyses, some are textbooks, and many carry only a
manuscript and supporting scripts. What has been missing is a concise
repository-level standard that every public docxology repository can satisfy
independently and that can be audited automatically across hundreds of
repositories.

This manuscript accompanies the reference repository
`docxology/template_docxology_public`. The repository serves two roles at once:
it documents the standard (`docs/repository-standard.md`) and it is a living
example of it, complete with tests, continuous integration, a rendered
manuscript, generated API docs, and a conformance checker. The standard is
deliberately minimal at the required layer and extensible at the recommended
layer: any repository that meets the required checks is predictable to
navigate, test, render, and version, while domain-specific rigor remains the
responsibility of the repository and the template's own acceptance processes.
