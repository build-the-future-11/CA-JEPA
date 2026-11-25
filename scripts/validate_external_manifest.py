#!/usr/bin/env python3
"""Validate the canonical external-data manifest and refuse leakage."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from ca_jepa.external_data import read_manifest, validate_manifest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--require-files", action="store_true")
    args = parser.parse_args()
    result = validate_manifest(read_manifest(args.manifest), require_files=args.require_files)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "rows": result["rows"], "errors": len(result["errors"]), "warnings": len(result["warnings"])}, indent=2))
    if result["status"] != "admissible":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
