#!/usr/bin/env bash
# Container entrypoint for the PAKDD27-PTIT reproducibility environment.
#
# Deliberately thin: it performs no science, only guards the runtime contract and
# hands control to the Python control plane.
#
#   docker compose run --rm research validate
#   docker compose run --rm research reproduce
#
set -euo pipefail

if [ ! -f /app/src/pakdd27/cli.py ]; then
  echo "FATAL: control plane missing at /app/src/pakdd27 — image is corrupt" >&2
  exit 2
fi

# Fail closed on a writable but unpinned interpreter: the lockfile hash is checked by
# `selfcheck`, so a rebuilt base image cannot silently change the numerics.
export PYTHONPATH="/app/src:/app/src/release:/app/src/experiments${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONHASHSEED="${PYTHONHASHSEED:-0}"
export MPLBACKEND="${MPLBACKEND:-Agg}"
export TZ="${TZ:-UTC}"

umask 002

exec python -X utf8 -m pakdd27.cli "$@"
