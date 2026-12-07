#!/usr/bin/env python3
"""Package a fully reconciled study; incomplete evidence is refused."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from ca_jepa.study_runtime import package_study


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repository-root", type=Path, default=Path("."))
    args = parser.parse_args()
    receipt = package_study(args.study, args.output, args.repository_root)
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
