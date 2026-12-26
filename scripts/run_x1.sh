#!/usr/bin/env bash
# Mission-DT -- one session of the campaign of experiment X1 (doc/x1.md).
#
# Creates the campaign when it does not exist yet, flies its next session
# and ends. scripts/run_x1.ps1 calls it again and again on Windows. After a
# power failure, run it again: it goes on from the last finished flight.
#
# Usage, from anywhere inside WSL2 or Linux:
#   bash scripts/run_x1.sh NAME [--seed HEX] [--rehearsal] [--settle S] \
#       [--copy-to FOLDER]
#
#   NAME         name of the campaign; its folder is results/scratch/x1/NAME
#   --seed       master seed, 32 hexadecimal digits; only for a new campaign
#   --rehearsal  10 flights in two sessions instead of 1,100 in eleven
#   --settle     seconds to wait before the first flight (default 0)
#   --copy-to    folder that receives the records and the results
#                (for example /mnt/d/Temp)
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
    echo "usage: run_x1.sh NAME [--seed HEX] [--rehearsal] [--settle S]" \
        "[--copy-to FOLDER]" >&2
    exit 2
}

NAME="${1:-}"
case "$NAME" in ''|-*|*[!A-Za-z0-9-]*) usage ;; esac
shift
SEED=""
NEW_ARGS=()
RUN_ARGS=()
while [ $# -gt 0 ]; do
    case "$1" in
        --seed) [ $# -ge 2 ] || usage; SEED="$2"; shift 2 ;;
        --rehearsal) NEW_ARGS+=(--rehearsal); shift ;;
        --settle) [ $# -ge 2 ] || usage; RUN_ARGS+=(--settle "$2"); shift 2 ;;
        --copy-to) [ $# -ge 2 ] || usage; RUN_ARGS+=(--copy-to "$2"); shift 2 ;;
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

FOLDER="results/scratch/x1/$NAME"
if [ ! -f "$FOLDER/campaign.json" ]; then
    if [ -z "$SEED" ]; then
        echo "error: campaign $NAME does not exist yet; give its master" \
            "seed with --seed" >&2
        exit 4
    fi
    "$PY" -m experiments.x1.campaign new "$FOLDER" --seed "$SEED" \
        ${NEW_ARGS[@]+"${NEW_ARGS[@]}"} || exit 4
elif [ -n "$SEED" ]; then
    echo "campaign $NAME exists: it goes on with its own seed"
fi
exec "$PY" -u -m experiments.x1.campaign run "$FOLDER" \
    ${RUN_ARGS[@]+"${RUN_ARGS[@]}"}
