# Development guide

Phase 2 of Mission-DT is built in packages P0 to P15 (one branch and one
pull request per package). This guide covers the setup, the checks every
change must pass, the experiment base and the workflow.

## Setup

Python 3.11 or newer (the reference setup uses 3.13) and a Mosquitto
broker for the integration tests and the experiments.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"  # add ,sitl for E6 and ,plots for figures
```

Mosquitto: `sudo apt install mosquitto` (Ubuntu and WSL2), `brew install
mosquitto` (macOS) or the Windows installer from mosquitto.org. The
experiments use the repository's `mosquitto.conf`:

```bash
sudo systemctl stop mosquitto      # if the system service is running
mosquitto -c mosquitto.conf -d
```

## Checks before every commit

```bash
ruff format .                       # PEP 8 formatting
ruff check .                        # lint
mypy                                # types
python -m pytest -m "unit or property"
python -m pytest -m integration     # with the broker running
```

The same checks run on GitHub Actions for every pull request and every
push to `main` (`.github/workflows/ci.yml`), five jobs in all. The macOS
job uses an Intel runner, so tests on Apple silicon are run locally. With
`HYPOTHESIS_PROFILE=ci` the property tests try more cases, as in CI.
Coverage: add `--cov` to pytest.

Rules for new code: type hints everywhere (mypy strict), a docstring for
every public module, class and function, tests in the matching folder
(`tests/unit`, `tests/property`, `tests/integration`). The code of Paper 1
keeps the exceptions listed in `pyproject.toml` until a package changes
it; that package then removes the exception for the file.

The rule on unpublished results (ADR 0007) has its own commit hook. In a
clone without a pre-commit hook, install it once:

```bash
cp scripts/hooks/pre-commit .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit     # Linux and macOS
```

A hook that already runs the unit tests makes the same check.

## Experiments

An experiment is a TOML specification in `experiments/specs/` plus a
trial function. The specification declares, before running, the factors,
methods, evaluation and calibration seeds, metrics with limits, paired
comparisons and the analysis rules. The unit of analysis is the trial:
one complete mission run with one seed (ADR 0004).

```bash
# quick smoke run (results/scratch/, ignored by git)
python -m mission_dt.bench run experiments/specs/x0-e1.toml --quick

# full run: results/<experiment>/<run id>/
python -m mission_dt.bench run experiments/specs/x0-e1.toml

# report again, check limits, compare with the baseline sessions
python -m mission_dt.bench report results/X0-E1/<run id>
python -m mission_dt.bench check results/X0-E1/<run id> \
    --baseline results/sessions/<baseline batch>

# resume an interrupted run
python -m mission_dt.bench run experiments/specs/x0-e1.toml \
    --resume results/X0-E1/<run id>
```

Each run directory holds `manifest.json` (specification, machine,
package versions, git commit), `trials.jsonl` (one line per trial),
`raw/` (large per-trial data), `report.md` and `report.json`.

### Where results go

Results of a paper that is not yet accepted are not published (ADR 0007).
Git ignores every new file under `results/`; the public results are the
ones that `.gitignore` lists. Store a finished batch in the private
repository `mission-dt-results`, in the folder of its paper, for example
`paper-2/sessions/<batch>/`, and keep unpublished numbers out of the
README, decision records, commit messages and pull requests. The private
batch is checked from this repository:

```bash
python -m mission_dt.bench check \
    ../mission-dt-results/paper-2/sessions/<batch>/s01/X0-E1/<run id> \
    --baseline results/sessions/20261220-2245
```

### Link emulation

Experiments can give each vehicle an emulated link with delay, loss,
bursts, outages, partitions or a measured trace, and faulty vehicles
(late, frozen, stuck, silent), declared in the specification (ADR 0006). Every
trial with links writes a per-message record, `raw/<number>-links.csv`.
`doc/link-emulation.md` describes the configuration and the record;
`experiments/specs/link-check.toml` checks the links end to end.

### Record of a mission

A mission can keep its messages and the true state of its vehicles in one
MCAP file (ADR 0009). Losses and faults can be applied to the file
afterwards, and `python -m mission_dt.record <file> --judge` says which
objectives were really met. `doc/mission-record.md` describes it.

### Simulated flights and load test

`scripts/setup_ardupilot.sh` builds the ArduPilot simulators and
`scripts/run_load_test.sh` measures how many missions of 15 vehicles the
computer flies at the same time (ADR 0010). They use a Python environment
of their own, because the packages of the timing sessions must not
change. `doc/load-test.md` describes both and how to fly one mission.

### Flights of X1 and X1b

`scripts/run_x1.ps1` and `scripts/run_x1b.ps1` (Windows) fly the campaigns
of these experiments in sessions and go on after an interruption (ADR 0011,
ADR 0014). `doc/x1.md` and `doc/x1b.md` describe the flights and the ranges
of their random draws.

### Verdicts

`mission_dt/monitor` says during a mission which objectives hold, are
violated or are not known (ADR 0012), and how likely the unknown ones are
to be met (ADR 0013). `python -m experiments.x1.evaluate`
judges the flights of X1 with it and with three simpler methods.
`doc/verdicts.md` describes both.

### X0 after every package

X0 runs the Paper 1 experiments E1 to E4 on the current core
(`experiments/specs/x0-e*.toml`). A package is done only when an X0
session passes its limits (frame p99 at most 125 ms, no overrun) and
shows no regression against the baseline sessions of the reference
machine.

#### The slowest frame at high N

At 75 agents or more, the slowest frame of an X0-E1 trial
(`frame_max_ms`) falls on nearly the same frame in most trials, on every
machine: frame 128 at 100 agents in 42 of the 50 trials of the baseline
batch, at about 2.6 times the trial median. The likely cause is one full
collection of Python's garbage collector: it starts after a given number
of allocated objects, which the core reaches at the same point of every
run, and it holds the interpreter lock while it lasts. A diagnostic run
showed one full collection at the slowest frame, and none with the
collector turned off.

The pause is far below the 125 ms deadline, so the code keeps the default
collector and X0 keeps measuring it. Read `frame_max_ms` at high N as a
property of the code more than of the machine, and use `frame_p50_ms` and
`frame_p99_ms` to compare machines.

### Sessions and baselines

Timing varies from one measurement session to the next, so a baseline is
a batch of sessions and the regression check compares a new session with
the prediction interval for one new session (ADR 0004). On the reference
machine, a batch runs unattended from Windows; each session starts on a
fresh WSL2 virtual machine:

```powershell
# in the Windows copy of the repository; close WSL windows, Docker
# Desktop, browsers and IDEs first
powershell -ExecutionPolicy Bypass -File scripts\run_sessions.ps1 `
    -Sessions 10 -CopyTo D:\Temp
```

Before a batch, quiet the workstation (ADR 0005). The checklist takes a
few minutes and keeps background work out of the measurements:

1. Task Manager, **Startup** tab: disable every entry except the audio
   driver and the Windows Security notification icon.
2. Microsoft Edge, **Settings > System and performance**: turn off
   **Startup boost** and **Continue running background extensions and
   apps when Microsoft Edge is closed**.
3. **Settings > Update & Security > Windows Update**: set **Active hours**
   to cover the night (for example 15:00 to 09:00) and turn off **Get the
   latest updates as soon as they're available**. Windows 10 is past its
   end of support and offers no pause.
4. **Automatic Maintenance** (run `wscui.cpl`, then **Maintenance >
   Change maintenance settings**): set it to 12:00 and clear **Allow
   scheduled maintenance to wake up my computer**.
5. Restart Windows, close every app (Feedback Hub included) and wait until
   Task Manager shows the CPU settled after the boot; Microsoft Defender
   finishes its startup scan within a few minutes.

`run_sessions.ps1` keeps the computer awake for the whole batch; the screen
may be locked, but do not sign out. The afternoon test batch, run without
the checklist, stayed within the night baseline in 514 of 515 checks: the
checklist guards against interruptions rather than narrowing the spread.
The current X0 baseline is `results/sessions/20261220-2245` (ten sessions
of commit 5275d94).

The batch goes to `results/sessions/<batch>/sNN/` in the WSL copy
(`-Quick` runs short sessions into `results/scratch/sessions/`). Each
session folder holds `session.json` and `session.log`; the batch folder
holds `batch.txt` and `sessions-<experiment>.md` with the spread of every
metric, and `~/mission-dt-<batch>.zip` packs it for review and for the
private repository. One session can also run by hand inside WSL2:

```bash
bash scripts/run_session.sh results/sessions/<batch>/s01 \
    experiments/specs/x0-e1.toml experiments/specs/x0-e2.toml
bash scripts/finish_batch.sh results/sessions/<batch>
python -m mission_dt.bench check <run dir> --baseline results/sessions/<batch>
```

A session stops before measuring when the installed packages differ from
the frozen constraints (exit status 11) or the code outside `results/` is
not committed (12). Later experiments use the same method: a session
batch as baseline, and one session for each check.

`check --baseline` ends with exit status 0 (pass), 1 (a limit or a trial
failed, or a regression is confirmed), 2 (usage or input error) or 3 (a
metric deviates from the baseline). After a 3, run a second session of the
same code and confirm:

```bash
python -m mission_dt.bench check <run dir> --baseline results/sessions/<batch> \
    --confirm <run dir of the second session>
```

Only deviations found in both sessions count as regressions; the others
are printed as notes.

### Sessions on a Linux server

On a Linux server, such as a cloud server with dedicated vCPUs, a batch
runs unattended with `scripts/run_batch_linux.sh`: the server reboots
before every session, as each WSL2 session starts on a fresh virtual
machine, and a systemd service runs one session after each boot as an
unprivileged user. Prepare an Ubuntu 24.04 server once, as root:

```bash
apt update && apt -y full-upgrade
apt install -y mosquitto git
systemctl disable --now mosquitto
systemctl disable --now apt-daily.timer apt-daily-upgrade.timer
adduser --disabled-password --gecos "" mdt
```

Then, as `mdt`, install Python 3.13.18 with uv, clone the repository into
`~/projetos/mission-dt` and install it with the frozen constraints, as in
Setup (`uv venv --python 3.13.18 --seed .venv`). Start a batch as root,
from that copy:

```bash
bash /home/mdt/projetos/mission-dt/scripts/run_batch_linux.sh start \
    --sessions 10 --tag hetzner-ccx23
mission-dt-batch status    # later, after logging in again
```

The server reboots at once and session s01 starts after the boot. The
batch goes to `results/sessions/<tag>-<UTC date>-<UTC time>/` of that copy
(`--quick` runs short sessions into `results/scratch/sessions/`), the log
to `/var/log/mission-dt-batch.log`, and at the end
`/home/mdt/mission-dt-<batch>.zip` packs the batch. An unplanned reboot
does not stop a batch: the cut session is not repeated and `batch.txt`
reports it. `mission-dt-batch stop` cancels a batch. Copy the archive
with `scp` before deleting a cloud server; a server that is switched off
is still billed.

Cloud servers are not used for timing baselines (ADR 0005): the shared
host of the ten-session test slowed down near minute 24 of every hour and
ran 1.8 times slower from early morning in Europe, which the regression
check cannot tell from a code change. Use them for portability runs and
for experiments that do not measure timing.

### Reference machine

Timing results come from one machine (ADR 0004 and ADR 0005): the
maintainer's Windows 10 workstation, running inside WSL2, with
`results/sessions/20261220-2245` as the X0 baseline. Use a copy of the
repository in the Linux file system (for example `~/mission-dt`), not under
`/mnt/c` or `/mnt/d`, and pin the run to one core as in Paper 1:

```bash
taskset -c 0 python -m mission_dt.bench run experiments/specs/x0-e1.toml
```

The manifest of every run records the machine, so results of different
machines are never mixed.

The package versions of the reference machine are frozen in
`constraints/reference-wsl2.txt`; install with it for timing runs:

```bash
python -m pip install -e ".[dev]" -c constraints/reference-wsl2.txt
```

Every manifest also records the installed package versions, and
`check --baseline` notes each version that differs from the baseline run.
See `constraints/README.md` for how the file is made and changed.

## Workflow

1. Create the package branch from an up-to-date `main`
   (`p0-experiment-base`, `p1-link-emulator`, ...).
2. Write the decision records of the package in `doc/adr/` and update
   `doc/asyncapi/` if messages change.
3. Commit with clear messages; run the checks above before each push.
4. Open a pull request to `main`; merge it only with green CI and a
   passing X0 run.
5. At the end of a milestone, tag the release and archive it on Zenodo
   (ADR 0003). The results of a paper join the release after its
   acceptance (ADR 0007).
