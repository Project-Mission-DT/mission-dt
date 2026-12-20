# 0003. Repository versioning, branches and pull requests

- Status: Accepted
- Date: 2026-12-19
- Package: P0

## Context

Each paper must cite the exact code that produced its results, and the
Phase 2 packages must reach `main` only after review. The repository
already uses a tag, a GitHub release and a Zenodo DOI for Paper 1
(`v1.0-sbesc2026`, `v1.0.1-sbesc2026`).

## Decision

- One repository. Each paper gets a tag, a GitHub release archived by
  Zenodo with a DOI, and a line in the README versions table;
  `CITATION.cff` carries the concept DOI.
- At the end of every milestone (A to D), the code, the scenarios and the
  recorded traces are released on Zenodo with a DOI.
- One branch per package (`p0-experiment-base`, `p1-...`), always merged
  into `main` through a pull request after review and green CI.
- Rulesets protect `main` (no force push, no deletion) and the version
  tags (`v*` cannot be moved or deleted).
- Only the maintainer's GitHub account appears as author of the commits.
  Changes are applied by hand from reviewed packages; nothing changes the
  repository automatically.

## Alternatives considered

- A maintenance branch per paper: unnecessary while papers only cite tags.
- A new repository for Phase 2, or one per package: splits the history
  and the citations.

## Consequences

- History is never rewritten; tags stay where Zenodo archived them.
- Each package ends with a pull request that runs CI and X0.
