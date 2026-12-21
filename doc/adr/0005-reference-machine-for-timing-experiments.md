# 0005. Reference machine for timing experiments

- Status: Accepted
- Date: 2026-12-21
- Package: P0

## Context

The regression check of ADR 0004 compares a new session with a baseline
batch of sessions, so the machine that runs the baselines sets how small a
regression can be told from noise. ADR 0004 named the maintainer's
Windows 10 workstation (WSL2) as the reference machine and put a cloud
server with dedicated vCPUs under test as a possible second reference
(decision D46), because it does not depend on one person's computer and
can be rented again by others.

Both machines ran X0 overnight, ten sessions each, from commit 5275d94,
with Python 3.13.18 and the packages of `constraints/reference-wsl2.txt`:

| | Workstation | Cloud server |
|---|---|---|
| Batch | `results/sessions/20261220-2245` | `results/sessions/hetzner-ccx23-20261221-0111` |
| Machine | Intel Core i7-9700, WSL2 on Windows 10, one core pinned | Hetzner CCX23, AMD EPYC-Milan under KVM, Ubuntu 24.04, one vCPU pinned |
| Sessions within all limits | 10 of 10 | 7 of 10 |
| Median CV of the session medians | 2.18% | 7.81% |
| Median 99% prediction half-width, without floors | 7.4% of the mean | 26.6% of the mean |
| Each session against the other nine, 99% with floors | 1 of 1,030 metric checks deviates | 3 of 1,030 |

Figures are computed from the run reports of the two batches: each
session is represented by the median of its trials, as in ADR 0004, and
the coefficient of variation (CV) and the half-width
t(0.995, 9) · sd · sqrt(1 + 1/10) are taken over the ten session medians
of each of the 87 lower-is-better metrics whose mean is not zero. The
cloud's spread is larger in 72 of the 87; by experiment, the median CV is
4.17% against 10.76% (X0-E1), 1.89% against 3.46% (X0-E2), 0.27% against
0.27% (X0-E3) and 0.41% against 3.57% (X0-E4).

The three failed cloud sessions (s02, s04 and s06) each failed X0-E1 at
100 agents in a single trial, on one or two frames of 157.7, 197.8 and
289.3 ms against the 125 ms deadline, while those trials' frame p99 stayed
between 23.4 and 26.9 ms. The per-frame times show two effects of the
shared host, neither present on the workstation:

- Near minute 24 of every hour (between HH:24:26 and HH:24:38 UTC, drifting
  about one second per hour), the cloud server slowed down for a few
  seconds. The three overruns are this event falling on a trial with 100
  agents; at 10 agents the same minute added about 1 ms to a few frames.
  The event kept the clock time while the server rebooted at other minutes
  before each session, so it did not start with the boot; steal time was
  not recorded, so its source (the host or a timed job in the server) is
  not known.
- From 06:58 UTC the typical frame at 100 agents (session median of the
  trial medians) went from 4.29 to 5.02 ms in sessions 1 to 6 to 7.58 to
  9.47 ms in sessions 7 to 10, 1.8 times slower on average, while core CPU
  use also rose (8.11 to 8.68% of one core before, 8.68 to 9.32% after):
  slower execution, not pauses. The workstation stayed at 6.54 to 7.13 ms
  all night. This step is the main source of the cloud's larger spread.

The night batch on the workstation ran after a quiet-machine checklist
(`doc/development.md`). The afternoon test batch `20261220-1356`, run
without it, stays within the night baseline in 514 of 515 checks, so the
checklist guards against interruptions rather than narrowing the spread.

## Decision

- The workstation (Windows 10, WSL2, one core pinned) is the reference
  machine for timing experiments, and `results/sessions/20261220-2245` is
  the X0 baseline of ADR 0004.
- Every batch on the workstation starts after the quiet-machine checklist.
- The cloud batch stays in the repository as evidence that X0 runs and
  meets its limits on other hardware, with its overruns reported; it is
  never a regression baseline, and cloud results are not mixed with
  reference results. The cloud server was deleted; a server image is kept
  for a later portability run.
- A dedicated bare-metal server of the LSA (PUCRS) is under evaluation: a
  quick X0 session passed on it on Dec 21, 2026 (Rocky Linux 8, two AMD
  EPYC 7453, mosquitto 2.0.18 built from source in the user's folder). A
  shared server cannot reboot before each session, so adopting it needs a
  session method of its own; a later record would supersede this one.

## Alternatives considered

- The cloud server as the reference: its spread is about 2.5 times the
  workstation's, so a regression would have to be about 3.6 times larger
  to be detected, and three of ten sessions failed for reasons outside the
  code. Every batch would also be billed.
- Both machines as references: a second baseline doubles the night batches
  and adds no sensitivity.
- Loosening the X0-E1 pass rule on the cloud (a few overruns allowed): it
  would hide real overruns, which the rule exists to catch.

## Consequences

- `check --baseline results/sessions/20261220-2245` is the regression
  check of X0 until a new baseline replaces it.
- Windows 10 no longer receives security updates; the risk is accepted
  for now, and the reference question is reopened when the LSA server has
  been evaluated or the workstation changes.
- The notes of the X0 specifications describe the reference machine;
  reports of other machines carry the same notes, so their manifests, not
  the notes, name the machine.
- A later batch on a virtual machine records steal time and processor
  frequency, so effects like the cloud's can be told apart.
- Experiments that do not measure timing (X0-E3 had the same spread on
  both machines) can run on other machines when the workstation is busy.
