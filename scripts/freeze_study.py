#!/usr/bin/env python3
"""Freeze a new immutable study directory from a YAML or JSON specification."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from ca_jepa.study_runtime import freeze_study


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repository-root", type=Path, default=Path("."))
    args = parser.parse_args()
    receipt = freeze_study(args.spec, args.output, args.repository_root)
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
