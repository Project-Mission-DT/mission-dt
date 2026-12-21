#!/usr/bin/env bash
# Mission-DT -- unattended batch of sessions on a Linux server (ADR 0004).
#
# The Linux counterpart of run_sessions.ps1. The server reboots before
# every session, so that each session starts on a freshly booted system,
# as each WSL2 session starts on a fresh virtual machine. A systemd
# service runs one session after each boot (scripts/run_session.sh, as an
# unprivileged user) and reboots, until the batch is complete; then it
# closes the batch with scripts/finish_batch.sh and disables itself. No
# attendance is needed: an unexpected reboot only moves the batch on to
# the next session, and the unfinished session shows up in batch.txt.
#
# Usage, as root on the server, from the repository of the run user:
#   bash scripts/run_batch_linux.sh start [--sessions K] [--user U]
#        [--tag T] [--settle S] [--quick] [--batch-dir DIR]
#        [--no-reboot-now] [SPEC...]
#   bash scripts/run_batch_linux.sh status
#   bash scripts/run_batch_linux.sh stop
# systemd runs "mission-dt-batch next" after every boot.
#
#   --sessions   number of sessions (default 10)
#   --user       user that runs the sessions and owns the repository
#                (default mdt)
#   --tag        name of the machine, first part of the batch name
#                (default cloud); the batch is results/sessions/<tag>-<UTC
#                date>-<UTC time>, or results/scratch/sessions/... with
#                --quick
#   --settle     seconds each session waits after boot (default 60)
#   --quick      short sessions, for a check of the procedure
#   --batch-dir  batch folder instead of the default (tests)
#   --no-reboot-now  do not reboot at the end of "start" (tests)
#   SPEC...      specifications (default: the four X0 specifications)
#
# Exit status: 0 ok; 2 usage error; 3 a batch is already in progress;
# 4 not root; 5 the user or the repository is not usable.
#
# Environment (optional, for tests): MDT_BATCH_STATE, MDT_BATCH_LOG,
# MDT_BATCH_UNIT, MDT_BATCH_BIN (where the state, log, systemd unit and
# the installed copy of this script go), MDT_BATCH_SYSTEMCTL and
# MDT_BATCH_REBOOT (commands), MDT_BATCH_ALLOW_NONROOT=1 and
# MDT_BATCH_RUN_AS_SELF=1 (run without root and without changing user).
# MDT_PYTHON, MDT_CONSTRAINTS and MDT_ALLOW_DIRTY pass on to the sessions
# only with MDT_BATCH_RUN_AS_SELF=1.

set -u

STATE="${MDT_BATCH_STATE:-/var/lib/mission-dt-batch/state}"
BATCH_LOG="${MDT_BATCH_LOG:-/var/log/mission-dt-batch.log}"
UNIT="${MDT_BATCH_UNIT:-/etc/systemd/system/mission-dt-batch.service}"
BIN="${MDT_BATCH_BIN:-/usr/local/sbin/mission-dt-batch}"
SYSTEMCTL="${MDT_BATCH_SYSTEMCTL:-systemctl}"
REBOOT="${MDT_BATCH_REBOOT:-systemctl reboot}"
SERVICE="$(basename "$UNIT")"
SAFE_PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"

DEFAULT_SPECS=(
    experiments/specs/x0-e1.toml
    experiments/specs/x0-e2.toml
    experiments/specs/x0-e3.toml
    experiments/specs/x0-e4.toml
)

log() {
    local line
    line="$(date -u +%Y-%m-%dT%H:%M:%SZ) $*"
    echo "$line"
    mkdir -p "$(dirname "$BATCH_LOG")" 2>/dev/null
    echo "$line" >>"$BATCH_LOG" 2>/dev/null
}

usage() {
    echo "usage: run_batch_linux.sh start [--sessions K] [--user U] [--tag T]" >&2
    echo "         [--settle S] [--quick] [--batch-dir DIR] [--no-reboot-now] [SPEC...]" >&2
    echo "       run_batch_linux.sh status | stop | next" >&2
    exit 2
}

need_root() {
    if [ "$(id -u)" -ne 0 ] && [ "${MDT_BATCH_ALLOW_NONROOT:-0}" != "1" ]; then
        echo "error: run as root (the batch installs a systemd service)" >&2
        exit 4
    fi
}

# State: one "KEY=value" per line; values never hold a newline.
state_get() {
    local key="$1"
    sed -n "s/^${key}=//p" "$STATE" | head -n 1
}

state_set() {
    local key="$1" value="$2" tmp
    tmp="$STATE.tmp"
    grep -v "^${key}=" "$STATE" >"$tmp" 2>/dev/null
    printf '%s=%s\n' "$key" "$value" >>"$tmp"
    mv "$tmp" "$STATE"
}

# Run a command as the run user, with that user's home.
run_as_user() {
    local user="$1"
    shift
    if [ "${MDT_BATCH_RUN_AS_SELF:-0}" = "1" ]; then
        "$@"
        return $?
    fi
    local home
    home="$(getent passwd "$user" | cut -d: -f6)"
    runuser -u "$user" -- env -i HOME="$home" USER="$user" LOGNAME="$user" \
        PATH="$SAFE_PATH" LANG=C.UTF-8 "$@"
}

write_unit() {
    mkdir -p "$(dirname "$UNIT")"
    cat >"$UNIT" <<EOF
# Written by scripts/run_batch_linux.sh of Mission-DT; removed by
# "run_batch_linux.sh stop". Runs one session of the batch after each boot.
[Unit]
Description=Mission-DT unattended session batch
Wants=network-online.target
After=network-online.target time-sync.target

[Service]
Type=simple
ExecStart=/bin/bash $BIN next
Restart=no

[Install]
WantedBy=multi-user.target
EOF
}

cmd_start() {
    local sessions=10 user=mdt tag=cloud settle=60 quick=0 batch="" reboot_now=1
    local specs=()
    while [ $# -gt 0 ]; do
        case "$1" in
            --sessions) sessions="${2:-}"; shift 2 ;;
            --user) user="${2:-}"; shift 2 ;;
            --tag) tag="${2:-}"; shift 2 ;;
            --settle) settle="${2:-}"; shift 2 ;;
            --quick) quick=1; shift ;;
            --batch-dir) batch="${2:-}"; shift 2 ;;
            --no-reboot-now) reboot_now=0; shift ;;
            --*) usage ;;
            *) specs+=("$1"); shift ;;
        esac
    done
    case "$sessions" in ''|*[!0-9]*) usage ;; esac
    if [ "$sessions" -lt 1 ] || [ "$sessions" -gt 100 ]; then
        echo "error: --sessions must be 1 to 100" >&2
        exit 2
    fi
    case "$settle" in ''|*[!0-9]*) usage ;; esac
    if [ "$settle" -gt 3600 ]; then
        echo "error: --settle must be 0 to 3600" >&2
        exit 2
    fi
    case "$tag" in ''|*[!A-Za-z0-9._-]*)
        echo "error: --tag may hold only letters, digits, '.', '_' and '-'" >&2
        exit 2 ;;
    esac
    [ ${#specs[@]} -gt 0 ] || specs=("${DEFAULT_SPECS[@]}")

    need_root

    if [ -f "$STATE" ]; then
        echo "error: a batch is in progress ($(state_get BATCH)); see 'status' or 'stop'" >&2
        exit 3
    fi

    local repo
    repo="$(cd "$(dirname "$0")/.." && pwd)"
    if [ ! -f "$repo/scripts/run_session.sh" ] || [ ! -f "$repo/scripts/finish_batch.sh" ]; then
        echo "error: no scripts/run_session.sh in $repo" >&2
        exit 5
    fi
    if [ "${MDT_BATCH_RUN_AS_SELF:-0}" != "1" ]; then
        if ! id -u "$user" >/dev/null 2>&1; then
            echo "error: no user $user" >&2
            exit 5
        fi
        if [ "$(stat -c %U "$repo")" != "$user" ]; then
            echo "error: $repo does not belong to $user" >&2
            exit 5
        fi
        if [ ! -x "$repo/.venv/bin/python" ]; then
            echo "error: no $repo/.venv (prepare the server first)" >&2
            exit 5
        fi
    fi
    local spec
    for spec in "${specs[@]}"; do
        if [ ! -f "$repo/$spec" ] && [ ! -f "$spec" ]; then
            echo "error: no specification $spec" >&2
            exit 5
        fi
    done

    local name
    name="${tag}-$(date -u +%Y%m%d-%H%M)"
    if [ -z "$batch" ]; then
        if [ "$quick" = "1" ]; then
            batch="results/scratch/sessions/$name"
        else
            batch="results/sessions/$name"
        fi
    fi
    case "$batch" in /*) local batch_path="$batch" ;; *) local batch_path="$repo/$batch" ;; esac
    if [ -e "$batch_path" ]; then
        echo "error: $batch already exists" >&2
        exit 3
    fi

    mkdir -p "$(dirname "$STATE")"
    : >"$STATE"
    state_set REPO "$repo"
    state_set RUN_USER "$user"
    state_set BATCH "$batch"
    state_set SESSIONS "$sessions"
    state_set NEXT 1
    state_set FAILED 0
    state_set SETTLE "$settle"
    state_set QUICK "$quick"
    state_set SPECS "${specs[*]}"
    state_set STARTED "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    chmod 644 "$STATE"

    mkdir -p "$(dirname "$BIN")"
    install -m 0755 "$0" "$BIN"
    write_unit
    $SYSTEMCTL daemon-reload
    $SYSTEMCTL enable "$SERVICE"

    log "batch $(basename "$batch"): $sessions sessions of ${specs[*]} as $user in $repo"
    log "batch folder: $batch"
    if [ "$reboot_now" = "1" ]; then
        log "rebooting now; session s01 starts after the boot"
        $REBOOT
    fi
    exit 0
}

close_batch() {
    local repo user batch sessions failed status
    repo="$(state_get REPO)"
    user="$(state_get RUN_USER)"
    batch="$(state_get BATCH)"
    sessions="$(state_get SESSIONS)"
    failed="$(state_get FAILED)"
    log "closing batch $(basename "$batch")"
    run_as_user "$user" bash "$repo/scripts/finish_batch.sh" "$batch" 2>&1 | tee -a "$BATCH_LOG"
    status=${PIPESTATUS[0]}
    log "finish_batch.sh exit status $status"
    $SYSTEMCTL disable "$SERVICE"
    cp "$STATE" "$STATE.last"
    rm -f "$STATE"
    log "batch $(basename "$batch") done: $((sessions - failed)) of $sessions sessions ended with exit status 0"
    log "the server stays on: copy the archive, then delete the server"
}

cmd_next() {
    need_root
    if [ ! -f "$STATE" ]; then
        log "no batch in progress; disabling $SERVICE"
        $SYSTEMCTL disable "$SERVICE"
        exit 0
    fi
    local repo user batch sessions next settle quick specs k name status
    repo="$(state_get REPO)"
    user="$(state_get RUN_USER)"
    batch="$(state_get BATCH)"
    sessions="$(state_get SESSIONS)"
    next="$(state_get NEXT)"
    settle="$(state_get SETTLE)"
    quick="$(state_get QUICK)"
    specs="$(state_get SPECS)"

    if [ "$next" -gt "$sessions" ]; then
        close_batch
        exit 0
    fi
    k="$next"
    name="$(printf 's%02d' "$k")"
    # Move on before measuring: a session cut short by a reboot is not
    # repeated, and batch.txt reports it as unfinished.
    state_set NEXT "$((k + 1))"

    local args=(--settle "$settle")
    [ "$quick" = "1" ] && args+=(--quick)
    log "session $name of $sessions: started"
    # shellcheck disable=SC2086  # the specifications are separate words
    run_as_user "$user" bash "$repo/scripts/run_session.sh" "${args[@]}" "$batch/$name" $specs
    status=$?
    log "session $name: exit status $status"
    if [ "$status" -ne 0 ]; then
        state_set FAILED "$(( $(state_get FAILED) + 1 ))"
    fi

    if [ "$k" -lt "$sessions" ]; then
        log "rebooting for session $(printf 's%02d' $((k + 1)))"
        $REBOOT
        exit 0
    fi
    close_batch
    exit 0
}

cmd_status() {
    if [ -f "$STATE" ]; then
        echo "batch in progress: $(basename "$(state_get BATCH)")"
        echo "  folder: $(state_get BATCH) in $(state_get REPO)"
        echo "  next session: $(state_get NEXT) of $(state_get SESSIONS)" \
            "(sessions with errors so far: $(state_get FAILED))"
        echo "  started: $(state_get STARTED)"
    elif [ -f "$STATE.last" ]; then
        echo "no batch in progress; last batch: $(sed -n 's/^BATCH=//p' "$STATE.last" | head -n 1)"
    else
        echo "no batch in progress"
    fi
    if [ -f "$BATCH_LOG" ]; then
        echo "last lines of $BATCH_LOG:"
        tail -n 8 "$BATCH_LOG"
    fi
    exit 0
}

cmd_stop() {
    need_root
    $SYSTEMCTL disable "$SERVICE"
    rm -f "$UNIT"
    $SYSTEMCTL daemon-reload
    if [ -f "$STATE" ]; then
        log "batch $(basename "$(state_get BATCH)") stopped by hand after session $(( $(state_get NEXT) - 1 ))"
        mv "$STATE" "$STATE.stopped"
    else
        log "no batch in progress; service removed"
    fi
    echo "A session that is running now goes on; 'systemctl stop $SERVICE' ends it."
    exit 0
}

[ $# -ge 1 ] || usage
command="$1"
shift
case "$command" in
    start) cmd_start "$@" ;;
    next) cmd_next ;;
    status) cmd_status ;;
    stop) cmd_stop ;;
    *) usage ;;
esac
