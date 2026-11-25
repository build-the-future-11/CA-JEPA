#!/usr/bin/env python3
"""Plan paired independent units from a practical margin and pilot SD."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from ca_jepa.study_design import paired_sample_size


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--meaningful-difference", type=float, required=True)
    parser.add_argument("--sd-of-differences", type=float, required=True)
    parser.add_argument("--power", type=float, default=0.8)
    parser.add_argument("--alpha", type=float, default=0.05)
    parser.add_argument("--attrition", type=float, default=0.0)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = paired_sample_size(
        meaningful_difference=args.meaningful_difference,
        sd_of_differences=args.sd_of_differences,
        power=args.power,
        alpha=args.alpha,
        attrition=args.attrition,
    )
    result["claim_boundary"] = (
        "Planning calculation only. Pilot SD must use independent well/experiment-level paired differences; "
        "frames, fields, horizons and seeds are not independent units."
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
