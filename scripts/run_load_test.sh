#!/usr/bin/env bash
# Mission-DT -- load test of simulated missions on this computer.
#
# Runs the model check (wind and current of the simulators) and the load
# test (how many missions of 15 vehicles fit at the same time), and packs
# the results into one archive. Build the simulators first with
# scripts/setup_ardupilot.sh.
#
# Usage, from anywhere inside WSL2 or Linux:
#   bash scripts/run_load_test.sh [--quick] [--copy-to FOLDER]
#
#   --quick    one short mission and two short checks, about 5 minutes
#   --copy-to  folder that receives a copy of the archive
#              (for example /mnt/d/Temp)
#
# The full test takes about 50 minutes. Leave the computer alone and awake
# while it runs. The results go to results/scratch/load-<UTC date>-<UTC
# time>/ and to ~/mission-dt-load-<UTC date>-<UTC time>.zip.
#
# Environment (optional):
#   MDT_ARDUPILOT  folder of the simulators (default ~/ardupilot-4.7.1/bin)
#   MDT_PYTHON     Python to use (default ~/ardupilot-4.7.1/venv/bin/python)
#
# Exit status: 0 the test ran, also when a level failed its limits, which
# is what it looks for; 1 it did not run to the end; 2 usage; 3 something
# is missing.

set -u

QUICK=""
COPY_TO=""
while [ $# -gt 0 ]; do
    case "$1" in
        --quick) QUICK="--quick"; shift ;;
        --copy-to) COPY_TO="${2:-}"; [ $# -ge 2 ] || exit 2; shift 2 ;;
        *) echo "usage: run_load_test.sh [--quick] [--copy-to FOLDER]" >&2
           exit 2 ;;
    esac
done
if [ -n "$COPY_TO" ] && [ ! -d "$COPY_TO" ]; then
    echo "error: no folder $COPY_TO" >&2
    exit 2
fi

REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO" || exit 2
export MDT_ARDUPILOT="${MDT_ARDUPILOT:-$HOME/ardupilot-4.7.1/bin}"
PY="${MDT_PYTHON:-$HOME/ardupilot-4.7.1/venv/bin/python}"
PATH="$PATH:/usr/sbin"

for program in "$PY" "$MDT_ARDUPILOT/ardurover" \
    "$MDT_ARDUPILOT/arducopter" mosquitto; do
    if ! command -v "$program" >/dev/null 2>&1; then
        echo "error: $program not found (see scripts/setup_ardupilot.sh)" >&2
        exit 3
    fi
done

NAME="load-$(date -u +%Y%m%d-%H%M%S)"
OUT="results/scratch/$NAME"
mkdir -p "$OUT"
export MDT_LOAD_FOLDER="$REPO/$OUT/flights"
echo "results: $OUT"
# -u: each trial reaches output.log as it ends, not in large blocks
"$PY" -u -m mission_dt.bench run experiments/specs/model-check.toml \
    experiments/specs/load-test.toml --out "$OUT" $QUICK 2>&1 |
    tee "$OUT/output.log"
STATUS=${PIPESTATUS[0]}

for report in "$OUT"/*/*/report.md; do
    [ -f "$report" ] || continue
    echo "== $(dirname "${report#"$OUT"/}")" | tee -a "$OUT/output.log"
    sed -n '/^## Limits/,$p' "$report" | tee -a "$OUT/output.log"
done

ZIP="$HOME/mission-dt-$NAME.zip"
"$PY" -m zipfile -c "$ZIP" "$OUT" || STATUS=1
echo "archive: $ZIP"
if [ -n "$COPY_TO" ]; then
    cp "$ZIP" "$COPY_TO/" && echo "copied to $COPY_TO/$(basename "$ZIP")"
fi
reports=$(find "$OUT" -name report.md | wc -l)
if [ "$reports" -ne 2 ]; then
    echo "error: the test did not run to the end (status $STATUS)" >&2
    exit 1
fi
echo "done"
