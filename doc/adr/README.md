# Architecture decision records

Each file records one architecture decision of Mission-DT: its context,
the decision, the alternatives considered and the consequences. Records
are written when the package that implements a decision starts, and are
never rewritten afterwards: a later decision supersedes an earlier one
with a new record that names it.

| No. | Title | Status | Date |
|---|---|---|---|
| [0001](0001-record-architecture-decisions.md) | Record architecture decisions | Accepted | 2026-12-18 |
| [0002](0002-code-quality-and-automated-tests.md) | Code quality and automated tests | Accepted | 2026-12-19 |
| [0003](0003-repository-versioning-branches-and-pull-requests.md) | Repository versioning, branches and pull requests | Accepted | 2026-12-19 |
| [0004](0004-experiment-runner-and-trial-level-statistics.md) | Experiment runner and trial-level statistics | Accepted | 2026-12-19 |
| [0005](0005-reference-machine-for-timing-experiments.md) | Reference machine for timing experiments | Accepted | 2026-12-21 |
| [0006](0006-link-emulation-and-fault-injection.md) | Link emulation and fault injection | Accepted | 2026-12-21 |
| [0007](0007-results-of-unpublished-papers.md) | Results of papers not yet accepted stay private | Accepted | 2026-12-22 |
| [0008](0008-mission-declaration-objectives-and-weights.md) | Mission declaration, objectives and weights | Accepted | 2026-12-25 |
| [0009](0009-mission-record-and-true-verdicts.md) | Record of a mission and true verdicts | Accepted | 2026-12-25 |
| [0010](0010-simulated-flights-and-load-test.md) | Simulated flights with ArduPilot and load test | Accepted | 2026-12-25 |
| [0011](0011-flights-of-experiment-x1.md) | Flights of experiment X1 | Accepted | 2026-12-26 |
| [0012](0012-verdicts-while-the-mission-runs.md) | Verdicts while the mission runs | Accepted | 2026-12-27 |
| [0013](0013-confidence-of-unknown-verdicts.md) | Confidence of unknown verdicts | Accepted | 2026-12-27 |
| [0014](0014-flights-of-experiment-x1b.md) | Flights of experiment X1b | Accepted | 2026-12-30 |

## Template

Copy the block below into `NNNN-short-title.md`, with the next free number.

```markdown
# NNNN. Title

- Status: Proposed | Accepted | Superseded by NNNN
- Date: YYYY-MM-DD
- Package: P#

## Context

What forces the decision: requirements, constraints, evidence.

## Decision

What was decided, in one paragraph or a short list.

## Alternatives considered

Each alternative and why it was not chosen.

## Consequences

What becomes easier or harder; follow-up work; how to check it.
```
