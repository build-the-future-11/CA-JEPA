#!/usr/bin/env python3
"""Execute or resume a frozen study matrix without overwriting attempts."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from ca_jepa.study_runtime import run_matrix


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, required=True)
    parser.add_argument("--repository-root", type=Path, default=Path("."))
    parser.add_argument("--max-workers", type=int, default=1)
    parser.add_argument("--retry-failed", action="store_true")
    args = parser.parse_args()
    results = run_matrix(
        args.study,
        args.repository_root,
        max_workers=args.max_workers,
        retry_failed=args.retry_failed,
    )
    print(json.dumps(results, indent=2, sort_keys=True))
    if any(result["status"] in {"failed", "blocked_failed_attempt"} for result in results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
