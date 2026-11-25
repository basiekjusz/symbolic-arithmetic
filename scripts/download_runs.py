"""Download the published model responses into runs/.

    uv run python scripts/download_runs.py                  # responses (about 300 MB)
    uv run python scripts/download_runs.py --activations    # also the probing activations (about 7 GB)
"""

from __future__ import annotations

import argparse
from pathlib import Path

from huggingface_hub import snapshot_download

ROOT = Path(__file__).resolve().parents[1]
REPO = "basiekjusz/symbolic-arithmetic-runs"
REVISION = "main"  # replaced by the commit of the release


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--activations", action="store_true")
    args = parser.parse_args()
    ignore = None if args.activations else ["probing/activations/*"]
    snapshot_download(REPO, repo_type="dataset", revision=REVISION, local_dir=ROOT / "runs", ignore_patterns=ignore)
    print(ROOT / "runs")


if __name__ == "__main__":
    main()
