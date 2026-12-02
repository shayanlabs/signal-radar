#!/usr/bin/env bash
# Daily run: collect, rank, invent ideas, then publish the data (Vercel rebuilds on push).
# Meant to be run by the systemd timer in ops/, from anywhere.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

# shellcheck disable=SC1091
source pipeline/.venv/bin/activate

signal-radar run

git add data web/data 2>/dev/null || git add data
if git diff --cached --quiet; then
  echo "daily: no data changes, nothing to publish"
  exit 0
fi

git commit -q -m "data: daily run $(date -u +%Y-%m-%d)"
git push -q origin main
echo "daily: published"

# The digest is off unless SIGNAL_RADAR_DIGEST_ENABLED=true in .env; a failure never fails the run.
signal-radar digest || echo "daily: digest not sent"
