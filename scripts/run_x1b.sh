#!/usr/bin/env bash
# Mission-DT -- one session of the campaign of experiment X1b (doc/x1b.md).
#
# Creates the campaign when it does not exist yet, flies its next session
# and ends. scripts/run_x1b.ps1 calls it again and again on Windows. After
# a power failure, run it again: it goes on from the last finished flight.
#
# Usage, from anywhere inside WSL2 or Linux:
#   bash scripts/run_x1b.sh FOLDER [--seed HEX] [--rehearsal] [--settle S]
#
#   FOLDER       folder of the campaign; it may be on a Windows disk, such
#                as /mnt/d/Temp/mission-dt-x1b-main
#   --seed       master seed, 32 hexadecimal digits; only for a new campaign
#   --rehearsal  10 flights in two sessions instead of 700 in fourteen
#   --settle     seconds to wait before the first flight (default 0)
#
# Environment (optional):
#   MDT_ARDUPILOT  folder of the simulators (default ~/ardupilot-4.7.1/bin)
#   MDT_PYTHON     Python to use (default ~/ardupilot-4.7.1/venv/bin/python)
#
# Exit status: 0 the session ended and there are more; 10 everything was
# flown; 3 a calibration flight went past a declared limit, so the
# evaluation does not start; 4 something must be put right first; 1 any
# other error; 2 usage.

set -u

usage() {
    echo "usage: run_x1b.sh FOLDER [--seed HEX] [--rehearsal]" \
        "[--settle S]" >&2
    exit 2
}

FOLDER="${1:-}"
case "$FOLDER" in ''|-*) usage ;; esac
shift
SEED=""
NEW_ARGS=()
RUN_ARGS=()
while [ $# -gt 0 ]; do
    case "$1" in
        --seed) [ $# -ge 2 ] || usage; SEED="$2"; shift 2 ;;
        --rehearsal) NEW_ARGS+=(--rehearsal); shift ;;
        --settle) [ $# -ge 2 ] || usage; RUN_ARGS+=(--settle "$2"); shift 2 ;;
        *) usage ;;
    esac
done

REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO" || exit 4
export MDT_ARDUPILOT="${MDT_ARDUPILOT:-$HOME/ardupilot-4.7.1/bin}"
PY="${MDT_PYTHON:-$HOME/ardupilot-4.7.1/venv/bin/python}"
PATH="$PATH:/usr/sbin"

for program in "$PY" "$MDT_ARDUPILOT/ardurover" \
    "$MDT_ARDUPILOT/arducopter" mosquitto; do
    if ! command -v "$program" >/dev/null 2>&1; then
        echo "error: $program not found (see scripts/setup_ardupilot.sh)" >&2
        exit 4
    fi
done

if [ ! -f "$FOLDER/campaign.json" ]; then
    if [ -z "$SEED" ]; then
        echo "error: there is no campaign in $FOLDER yet; give its master" \
            "seed with --seed" >&2
        exit 4
    fi
    "$PY" -m experiments.x1b.campaign new "$FOLDER" --seed "$SEED" \
        ${NEW_ARGS[@]+"${NEW_ARGS[@]}"} || exit 4
elif [ -n "$SEED" ]; then
    echo "the campaign exists: it goes on with its own seed"
fi
exec "$PY" -u -m experiments.x1b.campaign run "$FOLDER" \
    ${RUN_ARGS[@]+"${RUN_ARGS[@]}"}
