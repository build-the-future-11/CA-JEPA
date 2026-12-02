#!/usr/bin/env python3
"""Issue a frozen numerical/boundary hybrid batch using a prefix-only manifest."""
import argparse
import json
from pathlib import Path

from ca_jepa.bound_hybrid import issue_batch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--model-folder", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    receipt = issue_batch(args.manifest, args.model_folder, args.output)
    print(json.dumps({"status": receipt["status"], "complete": receipt["complete"],
                      "cases": len(receipt["cases"]), "receipt": str(args.output / "receipt.json")}))
    return 0 if receipt["complete"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
