# X0 pilot runs (Dec 20, 2026)

Two single runs of X0 (Paper 1 experiments E1 to E4 through the runner) on
the reference machine, before the session method of ADR 0004 existed. They
are kept as the evidence behind decision D44 (session-based baselines) and
are not part of any baseline.

| Folder | Started (local time) | Commit | Notes |
|---|---|---|---|
| `run1/` | Dec 20, 00:46 | 3f394d5 | WSL2 not restarted before the run. The manifests of E2 to E4 report uncommitted changes: the dirty check of that commit counted the untracked results of E1 (fixed in 8325546); the code was the same commit throughout. |
| `run2/` | Dec 20, 12:09 | 8325546 | Clean manifests. |

What they showed:

- With identical code and packages, tail metrics below a few milliseconds
  differed between the two runs by up to 43 %, in both directions, so a
  fixed 20 % tolerance against one run raised false regressions.
- Against the five-session test batch `results/sessions/20261220-1356`
  (fresh WSL2 virtual machine per session), run 2 passes every check with
  the floors of the specifications, while run 1 deviates on five
  heavy-load tail metrics (for example E1 with 75 agents, frame p99
  14.21 ms against a batch mean of 8.72 ms): conditions of a session must
  be controlled, which the session scripts now do.

Both runs used Python 3.13.18 and the frozen package versions of
`constraints/reference-wsl2.txt`, pinned to one core (`taskset -c 0`).
