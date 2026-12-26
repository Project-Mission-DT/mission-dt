#!/usr/bin/env bash
# Mission-DT -- build the ArduPilot simulators used by the experiments.
#
# Downloads the source of ArduPilot at one fixed version and builds the
# boat (ardurover) and the quadcopter (arducopter) for this computer. It
# also creates the Python environment that builds them and that runs
# scripts/run_load_test.sh. This environment is apart from the one of the
# timing sessions, whose packages must not change (ADR 0005). Nothing is
# installed in the system, and no root is needed.
#
# Usage, on Linux or WSL2:
#   bash scripts/setup_ardupilot.sh [FOLDER]
#
#   FOLDER  where everything goes (default ~/ardupilot-4.7.1, about 2 GB)
#
# The simulators end up in FOLDER/bin, with version.txt. Run it again
# after an interruption: it goes on from where it stopped.
#
# Environment (optional):
#   MDT_PYTHON  Python 3.11 or newer that creates the environment (default
#               .venv/bin/python of the repository, else python3)
#
# Exit status: 0 ok; 2 usage; 3 a program is missing; 4 the download
# failed or has another version; 5 the build failed.

set -u

TAG="Rover-4.7.1"   # the same commit as Copter-4.7.1
COMMIT="dbe792162d06cab66c3475fd5556bf7a120f119e"
URL="https://github.com/ArduPilot/ardupilot.git"

if [ $# -gt 1 ]; then
    echo "usage: setup_ardupilot.sh [FOLDER]" >&2
    exit 2
fi
FOLDER="${1:-$HOME/ardupilot-4.7.1}"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
PY="${MDT_PYTHON:-$REPO/.venv/bin/python}"
if [ -z "${MDT_PYTHON:-}" ] && [ ! -x "$PY" ]; then
    PY=python3
fi

missing=""
for program in git gcc g++ "$PY"; do
    command -v "$program" >/dev/null 2>&1 || missing="$missing $program"
done
if [ -n "$missing" ]; then
    echo "error: missing programs:$missing" >&2
    echo "On Ubuntu: sudo apt install git build-essential python3-venv" >&2
    exit 3
fi
if ! "$PY" -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
    echo "error: $PY is older than Python 3.11 (see MDT_PYTHON)" >&2
    exit 3
fi

SOURCE="$FOLDER/source"
VENV="$FOLDER/venv"
mkdir -p "$FOLDER/bin" || exit 4

if [ ! -d "$SOURCE/.git" ]; then
    echo "== downloading ArduPilot $TAG"
    rm -rf "$SOURCE"
    git clone --quiet --depth 1 --branch "$TAG" -c advice.detachedHead=false \
        "$URL" "$SOURCE" || exit 4
fi
if [ "$(git -C "$SOURCE" rev-parse HEAD)" != "$COMMIT" ]; then
    echo "error: $SOURCE is not at commit $COMMIT" >&2
    exit 4
fi
echo "== downloading its modules"
git -C "$SOURCE" submodule update --quiet --init --recursive --depth 1 ||
    exit 4

echo "== preparing the Python environment"
if [ ! -x "$VENV/bin/python" ]; then
    "$PY" -m venv "$VENV" || exit 3
fi
"$VENV/bin/python" -m pip install --quiet \
    "empy==3.3.4" "pexpect==4.9.0" "dronecan==1.0.27" "future==1.0.0" \
    "setuptools==84.2.1" "pymavlink==2.4.50" "paho-mqtt==2.2.0" "mcap==1.7.0" ||
    exit 5

cd "$SOURCE" || exit 5
echo "== configuring"
"$VENV/bin/python" ./waf configure --board sitl >"$FOLDER/configure.log" 2>&1 ||
    { tail -n 20 "$FOLDER/configure.log" >&2; exit 5; }
for vehicle in rover copter; do
    echo "== building $vehicle (several minutes; log: $FOLDER/$vehicle.log)"
    "$VENV/bin/python" ./waf "$vehicle" >"$FOLDER/$vehicle.log" 2>&1 ||
        { tail -n 20 "$FOLDER/$vehicle.log" >&2; exit 5; }
done
cp build/sitl/bin/ardurover build/sitl/bin/arducopter "$FOLDER/bin/" || exit 5
echo "ArduPilot 4.7.1, commit $COMMIT" >"$FOLDER/bin/version.txt"
echo "== done: $FOLDER/bin"
ls -l "$FOLDER/bin"
