#!/usr/bin/env python3
"""Reconcile a frozen study from its declared slots and retained receipts."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from ca_jepa.study_runtime import reconcile_study


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, required=True)
    parser.add_argument("--repository-root", type=Path, default=Path("."))
    args = parser.parse_args()
    reconciliation = reconcile_study(args.study, args.repository_root)
    print(json.dumps(reconciliation, indent=2, sort_keys=True))
    if reconciliation["status"] != "complete":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
