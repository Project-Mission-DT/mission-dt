# 0004. Experiment runner and trial-level statistics

- Status: Accepted
- Date: 2026-12-19
- Package: P0

## Context

Experiments X0 to X15 compare methods (for example, confidence-guided and
confidence-blind monitors) under delay and loss. Frames and messages of
one mission run are strongly autocorrelated; treating them as
independent samples inflates the sample size and gives falsely narrow
confidence intervals. The Paper 1 scripts also left the virtual agents
unseeded, so no trial could be repeated exactly.

## Decision

- **Unit of analysis:** the trial, one complete mission run with one seed.
- **Specifications** in TOML (`experiments/specs/`) declare, before any
  run: factors, methods, evaluation seeds and separate calibration seeds,
  metrics with their pass limits, paired comparisons and the analysis
  rules (exclusions included).
- **Paired design:** every method runs on the same seeds; methods run
  back to back for each seed and configuration, so slow drifts of the
  machine stay out of the differences. Package P1 replays the same loss
  patterns for every method.
- **Statistics** (`mission_dt.bench.stats`): per-seed differences between
  methods, summarised by the median (or mean) with a percentile bootstrap
  interval that resamples whole trials. Percentiles inside a trial follow
  the rank rule of the Paper 1 scripts, so X0 stays comparable with E1 to
  E6.
- **Records:** each run directory holds the specification, the machine
  description and the git commit (`manifest.json`), one JSON line per
  trial (`trials.jsonl`) and large per-trial data (`raw/`). Failed and
  excluded trials are recorded with their reason, never dropped. An
  interrupted run resumes without repeating trials.
- **Seeds:** each virtual agent has its own random generator, seeded from
  the trial seed (`mission_dt.agents.derive_seed`); unseeded runs behave
  as in Paper 1.
- **X0** (Paper 1 E1 to E4 through the runner) runs after every package,
  with absolute limits (frame p99 at most 125 ms, no overrun) and a
  regression check of medians against a baseline run (20% tolerance).
- **Reference machine** for timing: the maintainer's Windows 10
  workstation, running the experiments inside WSL2 from a copy in the
  Linux file system, pinned to one core (`taskset -c 0`); other machines
  are added later with the same specifications.
- **Reference environment:** the package versions of the reference
  machine are frozen in `constraints/reference-wsl2.txt` and change only
  in a commit of their own, followed by a new X0 baseline. Every manifest
  records the installed package versions, and the baseline check notes
  each version that differs.

## Alternatives considered

- Pooling frames or messages across runs: violates independence.
- Parametric tests on means: time metrics are heavy-tailed.
- Reusing the Paper 1 aggregation script: it pools raw samples across
  repetitions.

## Consequences

- Every experiment of P1 to P15 is a specification plus a trial function.
- Reports state the counts of included, excluded and failed trials and
  the rules declared before running.
- Timing results from different machines are not mixed; each report
  names its machine and its package versions.
- CI installs without the frozen versions, so it tests the newest versions
  that `pyproject.toml` allows; a failure there that the reference machine
  does not show points to a package update.
