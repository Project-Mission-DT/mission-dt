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
  regression check against baseline sessions (below).
- **Sessions:** a session is one unattended pass over the specifications
  of an experiment on the reference machine (`scripts/run_session.sh`),
  each started on a fresh WSL2 virtual machine after a settling time
  (`scripts/run_sessions.ps1`). On a Linux server the server reboots
  before every session instead, and a systemd service runs one session
  after each boot (`scripts/run_batch_linux.sh`); background package
  updates are switched off there during the batches. Timing varies from
  session to session,
  not only from trial to trial: two X0 sessions with the same code and
  packages differed by up to 43% on tail metrics below a few
  milliseconds, in both directions. Within a session, the trial stays the
  unit of analysis; across time, the session is: each session is
  summarised by the median of its trials.
- **Baseline and regression check:** the baseline of an experiment is a
  batch of sessions (X0: K = 10, run in one night: batch
  `results/sessions/20261220-2245`, which replaced the five-session test
  batch of Dec 20, 2026). A metric of a new session
  deviates when its median is worse than the mean of the baseline session
  medians by more than the half-width of the 99% prediction interval for
  one new session, t(0.995, K - 1) · sd · sqrt(1 + 1/K), and by more than
  the metric's floor. A regression is a deviation that a second session of
  the same code shows again on the same metric (`check --confirm`); a
  single deviation asks for that second session (exit status 3). The 99%
  level and the confirmation keep false alarms rare although a session
  tests about a hundred metrics: in the test batch, each session checked
  against the other four flagged 2 of 20 session checks at 95% and 1 at
  99%, and no metric twice. Floors are declared in the specifications
  (X0: 1 ms for times, 1 percentage point for CPU, 1 MiB for memory,
  0.05 m for position errors, 0.2 m for the maximum stale error, 0.5
  degrees for heading). Against a single baseline run, the check falls
  back to a 20% relative tolerance with the same floors. The same method
  serves later experiments: their baselines are session batches too, and
  comparisons of methods inside one package stay paired within each
  session.
- **Reference machine** for timing: the maintainer's Windows 10
  workstation, running the experiments inside WSL2 from a copy in the
  Linux file system, pinned to one core (`taskset -c 0`); other machines
  are added later with the same specifications. A cloud server with
  dedicated vCPUs (Hetzner CCX23: 4 AMD vCPUs, 16 GB, Ubuntu 24.04, the
  same Python and package versions) ran a ten-session batch beside the
  workstation's night batch, whose spread was to decide whether it serves
  as a second reference (decision D46); ADR 0005 records the outcome: the
  workstation stays the only reference. A cloud server is created for each
  batch and deleted afterwards; its processor model, recorded in every
  manifest, can change from one server to the next.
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
- A fixed relative tolerance against one baseline run: it flagged false
  regressions between two sessions of identical code.
- Pinning the WSL2 virtual CPU to a physical core: WSL2 exposes no such
  setting; bare-metal Linux is the option if session spread proves too
  large.

## Consequences

- Every experiment of P1 to P15 is a specification plus a trial function.
- Reports state the counts of included, excluded and failed trials and
  the rules declared before running.
- Timing results from different machines are not mixed; each report
  names its machine and its package versions. Batches of a server carry
  its name in the batch name (for example
  `results/sessions/hetzner-ccx23-20261221-0111/`).
- CI installs without the frozen versions, so it tests the newest versions
  that `pyproject.toml` allows; a failure there that the reference machine
  does not show points to a package update.
- A baseline costs one night of machine time (about ten hours for X0 with
  K = 10); a regression check costs one session.
- Session summaries (`python -m mission_dt.bench sessions`) report, per
  metric, the mean, standard deviation and prediction half-width over the
  sessions, so the measurement noise of the reference machine is on
  record. They name runs by relative paths only.
- A suspected regression costs one more session before it is confirmed
  or dismissed.
- The two single X0 runs of Dec 20, 2026 that led to this method are kept
  in `results/x0-pilot/` as evidence (decision D44).
