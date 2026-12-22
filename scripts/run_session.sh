#!/usr/bin/env bash
# Mission-DT -- one measurement session (ADR 0004, baseline sessions).
#
# A session checks the environment, starts the broker pinned to one core,
# runs the given specifications pinned to the same core, checks their
# limits and writes session.json and session.log in its folder. It needs
# no attendance; scripts/run_sessions.ps1 runs several sessions in a row.
#
# Usage, from anywhere inside WSL2 or Linux:
#   bash scripts/run_session.sh [--quick] [--settle S] [--core N] \
#       OUT SPEC [SPEC ...]
#
#   OUT      session folder, relative to the repository root
#            (for example results/sessions/20261221-2200/s01)
#   --quick  short smoke run with the [quick] overrides of each spec
#   --settle seconds to wait before the first trial (default 60), so that
#            services started by a fresh WSL boot settle first
#   --core   CPU to pin broker and experiments to (default 0)
#
# Environment (optional):
#   MDT_PYTHON       Python to use (default .venv/bin/python of the repo)
#   MDT_CONSTRAINTS  frozen versions to check against (default
#                    constraints/reference-wsl2.txt; "none" skips the check)
#   MDT_ALLOW_DIRTY  1 to run with uncommitted code (tests only)
#
# Exit status: 0 all runs passed their limits; 1 a run failed a trial or
# a limit; 2 usage; 10 no Python; 11 installed versions differ from the
# constraints; 12 uncommitted code; 13 broker did not start; 14 no taskset.

set -u

QUICK=""
SETTLE=60
CORE=0
while [ $# -gt 0 ]; do
    case "$1" in
        --quick) QUICK="--quick"; shift ;;
        --settle) SETTLE="${2:-}"; shift 2 ;;
        --core) CORE="${2:-}"; shift 2 ;;
        --) shift; break ;;
        -*) echo "unknown option $1" >&2; exit 2 ;;
        *) break ;;
    esac
done
if [ $# -lt 2 ]; then
    echo "usage: run_session.sh [--quick] [--settle S] [--core N] OUT SPEC..." >&2
    exit 2
fi
case "$SETTLE" in ''|*[!0-9]*) echo "--settle needs seconds" >&2; exit 2 ;; esac
case "$CORE" in ''|*[!0-9]*) echo "--core needs a CPU number" >&2; exit 2 ;; esac
OUT="$1"
shift
SPECS=("$@")

REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO" || exit 2
mkdir -p "$OUT"
LOG="$OUT/session.log"
STARTED="$(date -u +%Y-%m-%dT%H:%M:%SZ)"

log() {
    echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) $*" | tee -a "$LOG"
}

PY="${MDT_PYTHON:-$REPO/.venv/bin/python}"
CONSTRAINTS="${MDT_CONSTRAINTS:-constraints/reference-wsl2.txt}"
BROKER_PID=""
BROKER_STARTED=false
RUN_STATUS=""
CHECKS_FAILED=0

finish() {
    local status="$1"
    if [ -n "$BROKER_PID" ]; then
        kill "$BROKER_PID" 2>/dev/null
        wait "$BROKER_PID" 2>/dev/null
    fi
    if [ -x "$PY" ] || command -v "$PY" >/dev/null 2>&1; then
        MDT_OUT="$OUT" MDT_STARTED="$STARTED" MDT_STATUS="$status" \
        MDT_RUN_STATUS="$RUN_STATUS" MDT_CHECKS_FAILED="$CHECKS_FAILED" \
        MDT_BROKER_STARTED="$BROKER_STARTED" MDT_QUICK="$QUICK" \
        MDT_SETTLE="$SETTLE" MDT_CORE="$CORE" \
        "$PY" - "${SPECS[@]}" <<'PYEOF'
import datetime
import json
import os
import pathlib
import sys

out = pathlib.Path(os.environ["MDT_OUT"])
runs = sorted(str(p.parent.relative_to(out)) for p in out.rglob("manifest.json"))
info = {
    "session": out.name,
    "started_utc": os.environ["MDT_STARTED"],
    "ended_utc": datetime.datetime.now(datetime.timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    ),
    "exit_status": int(os.environ["MDT_STATUS"]),
    "run_status": int(os.environ["MDT_RUN_STATUS"] or -1),
    "checks_failed": int(os.environ["MDT_CHECKS_FAILED"]),
    "broker_started_by_session": os.environ["MDT_BROKER_STARTED"] == "true",
    "quick": bool(os.environ["MDT_QUICK"]),
    "settle_s": int(os.environ["MDT_SETTLE"]),
    "core": int(os.environ["MDT_CORE"]),
    "specs": sys.argv[1:],
    "runs": runs,
}
(out / "session.json").write_text(json.dumps(info, indent=2) + "\n")
PYEOF
    fi
    log "session ended with exit status $status"
    exit "$status"
}

log "session $OUT: specs ${SPECS[*]} ${QUICK:+(quick)}"

# 1) Python of the project
if ! [ -x "$PY" ] && ! command -v "$PY" >/dev/null 2>&1; then
    log "error: no Python at $PY (create the .venv first)"
    exit 10
fi
log "python: $("$PY" --version 2>&1)"

# 2) Installed versions against the frozen constraints
if [ "$CONSTRAINTS" != "none" ]; then
    if [ ! -f "$CONSTRAINTS" ]; then
        log "error: $CONSTRAINTS not found (MDT_CONSTRAINTS=none skips the check)"
        finish 11
    fi
    if ! diff <(grep -v '^\s*#' "$CONSTRAINTS" | grep -v '^\s*$' | sort) \
              <("$PY" -m pip freeze --exclude-editable | sort) >>"$LOG" 2>&1; then
        log "error: installed packages differ from $CONSTRAINTS (diff above)"
        finish 11
    fi
    log "packages: as in $CONSTRAINTS"
fi

# 3) The code must be committed (results/ does not count)
if ! "$PY" - <<'PYEOF' >>"$LOG" 2>&1
import sys
from mission_dt.bench.machine import git_state
state = git_state()
print("code:", state)
sys.exit(1 if state.get("dirty") else 0)
PYEOF
then
    if [ "${MDT_ALLOW_DIRTY:-0}" = "1" ]; then
        log "warning: uncommitted code (allowed by MDT_ALLOW_DIRTY)"
    else
        log "error: uncommitted code outside results/ (see git status)"
        finish 12
    fi
fi

# 4) Pinning
if ! command -v taskset >/dev/null 2>&1; then
    log "error: taskset not found"
    finish 14
fi

broker_up() {
    "$PY" -c 'import socket,sys
try:
    socket.create_connection(("127.0.0.1", 1883), timeout=0.5).close()
except OSError:
    sys.exit(1)'
}

# 5) Let a fresh boot settle
if [ "$SETTLE" -gt 0 ]; then
    log "settling for $SETTLE s"
    sleep "$SETTLE"
fi

# 6) Broker, pinned like the experiments
if broker_up; then
    log "warning: a broker already listens on 127.0.0.1:1883; using it (not pinned by this session)"
else
    MOSQ="$(command -v mosquitto || echo /usr/sbin/mosquitto)"
    if [ ! -x "$MOSQ" ]; then
        log "error: mosquitto not found"
        finish 13
    fi
    taskset -c "$CORE" "$MOSQ" -c mosquitto.conf >>"$OUT/broker.log" 2>&1 &
    BROKER_PID=$!
    BROKER_STARTED=true
    for _ in $(seq 1 50); do
        broker_up && break
        sleep 0.2
    done
    if ! broker_up; then
        log "error: the broker did not start (see broker.log)"
        finish 13
    fi
    log "broker started on CPU $CORE (pid $BROKER_PID)"
fi

# 7) Experiments, pinned to the same CPU
log "running the specifications"
# -u: each trial reaches session.log as it ends, not in large blocks
taskset -c "$CORE" "$PY" -u -m mission_dt.bench run "${SPECS[@]}" --out "$OUT" $QUICK 2>&1 | tee -a "$LOG"
RUN_STATUS=${PIPESTATUS[0]}
log "runner exit status $RUN_STATUS"

# 8) Limits of every run of the session
while IFS= read -r manifest; do
    run_dir="$(dirname "$manifest")"
    result="$("$PY" -m mission_dt.bench check "$run_dir" 2>&1)"
    status=$?
    log "check $run_dir: $result"
    if [ "$status" -ne 0 ]; then
        CHECKS_FAILED=$((CHECKS_FAILED + 1))
    fi
done < <(find "$OUT" -name manifest.json | sort)

if [ "$RUN_STATUS" -eq 0 ] && [ "$CHECKS_FAILED" -eq 0 ]; then
    finish 0
fi
finish 1
