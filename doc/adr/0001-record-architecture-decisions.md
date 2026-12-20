# 0001. Record architecture decisions

- Status: Accepted
- Date: 2026-12-18
- Package: P0

## Context

Phase 2 builds the full Mission-DT platform in packages P0 to P15, over
more than a year, with results that feed a thesis and several papers.
Architecture choices (transport, vehicle descriptions, mission language,
control mode) must stay traceable to their reasons, and a new person must
be able to continue the work from the repository alone.

## Decision

Every architecture decision is recorded in `doc/adr/` as a short
Markdown file with context, decision, alternatives and consequences
(template in `README.md`). A record is written when the package that
implements the decision starts. Accepted records are not edited; a new
record supersedes an old one. Message contracts are described in
AsyncAPI (`doc/asyncapi/`); arc42 and C4 diagrams follow once the Phase 2
architecture stabilizes.

## Alternatives considered

- Decisions only in commit messages and issues: scattered, hard to find.
- A full arc42 document from the start: too heavy while the architecture
  still changes package by package.

## Consequences

- A package is done only when its design decisions have records and any
  message change is in the AsyncAPI description.
- Research decisions (questions, baselines, scope) are kept in the
  project's research record, not here.
