#!/usr/bin/env bash
# Mission-DT -- close a batch of sessions (ADR 0004, baseline sessions).
#
# Lists the outcome of every session, writes sessions-<experiment>.md and
# .json (how each metric varies over the sessions) into the batch folder,
# and packs the batch into ~/mission-dt-<batch>.zip for review.
#
# Usage, from anywhere inside WSL2 or Linux:
#   bash scripts/finish_batch.sh BATCH [COPY_TO]
#
#   BATCH    batch folder, relative to the repository root
#            (for example results/sessions/20261221-2200)
#   COPY_TO  optional folder that receives a copy of the archive
#            (for example /mnt/d/Temp)
#
# Environment (optional): MDT_PYTHON, as in run_session.sh.

set -u

if [ $# -lt 1 ]; then
    echo "usage: finish_batch.sh BATCH [COPY_TO]" >&2
    exit 2
fi
BATCH="$1"
COPY_TO="${2:-}"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO" || exit 2
PY="${MDT_PYTHON:-$REPO/.venv/bin/python}"
if [ ! -d "$BATCH" ]; then
    echo "error: no batch folder $BATCH" >&2
    exit 2
fi
SUMMARY="$BATCH/batch.txt"

"$PY" - "$BATCH" <<'PYEOF' | tee "$SUMMARY"
import json
import pathlib
import sys

batch = pathlib.Path(sys.argv[1])
sessions = sorted(p for p in batch.iterdir() if p.is_dir())
ok = 0
print(f"batch {batch.name}")
for s in sessions:
    info_path = s / "session.json"
    if not info_path.exists():
        print(f"  {s.name}: no session.json (session did not finish)")
        continue
    info = json.loads(info_path.read_text())
    ok += info["exit_status"] == 0
    print(
        f"  {s.name}: exit {info['exit_status']}, {len(info['runs'])} runs, "
        f"{info['started_utc']} to {info['ended_utc']}"
    )
print(f"sessions ok: {ok} of {len(sessions)}")
PYEOF

if ! "$PY" -m mission_dt.bench sessions "$BATCH" 2>&1 | tee -a "$SUMMARY"; then
    echo "warning: no session summaries" | tee -a "$SUMMARY"
fi

NAME="mission-dt-$(basename "$BATCH")"
ZIP="$HOME/$NAME.zip"
# batch.txt may be committed: it names the archive without the home folder
# and is complete before it is packed, so the archive holds the same file.
echo "archive: ~/$NAME.zip" | tee -a "$SUMMARY"
rm -f "$ZIP"
"$PY" -m zipfile -c "$ZIP" "$BATCH"
# The copy is reported on the terminal only: its folder is a machine path.
if [ -n "$COPY_TO" ]; then
    if cp "$ZIP" "$COPY_TO/"; then
        echo "copied to $COPY_TO/$NAME.zip"
    else
        echo "warning: could not copy the archive to $COPY_TO"
    fi
fi
