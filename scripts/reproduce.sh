#!/usr/bin/env bash
# Regenerate the problem sets and every table and figure of the thesis from the published responses.
# No API calls. The probes take about 3 hours on 8 CPU cores; pass --skip-probes to reuse
# results/probing/analysis.json (the figures and report are still redrawn).
set -euo pipefail
cd "$(dirname "$0")/.."

uv run python -m symarith.data
if [ "${1:-}" = "--skip-probes" ]; then
  uv run python scripts/download_runs.py
  uv run python -m symarith.analysis.probing --figures-only
else
  uv run python scripts/download_runs.py --activations
  uv run python -m symarith.analysis.probing
fi
uv run python -m symarith.analysis.main
uv run python -m symarith.analysis.io
uv run python -m symarith.analysis.errors
uv run python -m symarith.analysis.stress
uv run python -m symarith.analysis.milestones
