#!/usr/bin/env python3
"""Build a new allowlisted public distribution and fail closed on audit."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from ca_jepa.distribution import build_distribution, load_policy


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--policy", type=Path, required=True)
    args = parser.parse_args()
    report = build_distribution(args.source, args.destination, load_policy(args.policy))
    print(json.dumps({key: value for key, value in report.items() if key != "hashes"}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
