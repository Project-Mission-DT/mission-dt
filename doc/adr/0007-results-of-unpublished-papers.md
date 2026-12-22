# 0007. Results of papers not yet accepted stay private

- Status: Accepted
- Date: 2026-12-22
- Package: none (repository rule, after P1)

## Context

The repository is public and holds the results of Paper 1 and the first
X0 batches. The next packages produce the results of Paper 2 and of later
papers, which should not be public before each paper is accepted. The code
stays public (ADR 0003).

## Decision

- Results of a paper that is not yet accepted stay in a private repository
  of the organization, `mission-dt-results`, with one folder per paper.
- When a paper is accepted, its folder goes to this repository, with the
  version and the DOI of the paper. If a paper is rejected, its results
  stay private until another venue accepts it.
- The rule covers every place where results can show: files under
  `results/`, the README, decision records, commit messages and
  descriptions of pull requests.
- The X0 batches that were in `main` on Dec 22, 2026 stay there; every
  later batch goes to the private repository, a new baseline included.
- `.gitignore` ignores everything under `results/` except the public
  results it lists. A unit test, which CI runs, and the hook
  `scripts/hooks/pre-commit` refuse a result staged by force.

This record narrows ADR 0003 in one point: recorded traces that belong to
the results of a paper are released with that paper, not at the end of the
milestone.

## Alternatives considered

- Publish results as they come: others could use or judge them before the
  paper is reviewed.
- Keep the code private too: it would also hide the ideas, but it breaks
  the public history that the project has kept since Paper 1.
- One private repository per paper: more places to manage. Making a shared
  private repository public instead of copying a folder would also expose
  the results of later papers.

## Consequences

- Each run records its commit in `manifest.json`, so a private result
  still points to the public code that produced it.
- Reviewers can receive the data through a restricted record.
- `check --baseline` takes any folder, so a private batch is checked
  against the public baseline, and later against a private one.
- Releasing the results of a paper takes one line per folder in
  `.gitignore`.
- CI runs after a push, so only `.gitignore` and the hook act before a
  file becomes public.
