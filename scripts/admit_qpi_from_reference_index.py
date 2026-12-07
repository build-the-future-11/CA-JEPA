#!/usr/bin/env python3
"""Reproduce QPI overlap admission from the committed non-QPI reference index."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import tifffile

from ca_jepa.biological import perceptual_hash


def admit(receipt_path: Path, reference_index_path: Path) -> dict[str, object]:
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    references = json.loads(reference_index_path.read_text(encoding="utf-8"))
    references = [row for row in references if row.get("source") != "qpi_pretraining"]
    if not references or any("dhash" not in row for row in references):
        raise ValueError("A nonempty fingerprint reference index is required")
    fingerprint_references = [
        (row["id"], int(row["dhash"], 16)) for row in references if not row.get("constant", False)
    ]
    raw_hashes = {row["raw_sha256"] for row in references if row.get("raw_sha256")}
    included: list[dict[str, object]] = []
    excluded: list[dict[str, object]] = []
    for row in receipt["rows"]:
        path = Path(row["path"])
        payload = path.read_bytes()
        if hashlib.sha256(payload).hexdigest() != row["sha256"]:
            raise ValueError(f"Changed QPI image: {path}")
        raw = tifffile.imread(path).astype(float)
        if raw.ndim != 2 or not np.isfinite(raw).all():
            raise ValueError(f"Invalid QPI image: {path}")
        low, high = np.percentile(raw, [1, 99])
        scaled = np.clip((raw - low) / max(high - low, 1e-6) * 255, 0, 255).astype("uint8")
        fingerprint = perceptual_hash(scaled)
        value = int(fingerprint, 16)
        matches: list[dict[str, object]] = [
            {"reference": identity, "hamming_distance": (value ^ reference).bit_count()}
            for identity, reference in fingerprint_references
            if (value ^ reference).bit_count() <= 4
        ]
        if row["sha256"] in raw_hashes:
            matches.append({"reference": row["sha256"], "exact": True})
        if matches:
            excluded.append({**row, "reason": "conservative_overlap_candidate", "matches": matches})
        else:
            included.append({**row, "perceptual_hash": fingerprint})
    return {
        **receipt,
        "rows": included,
        "excluded": excluded,
        "overlap_screen": {
            "references": len(references),
            "distance_threshold": 4,
            "excluded_fields": len(excluded),
            "source_receipt_sha256": hashlib.sha256(receipt_path.read_bytes()).hexdigest(),
            "limitation": "Exact hashes plus dHash screen; no proof of absence of all transformed duplicates.",
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--reference-index", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    result = admit(args.receipt, args.reference_index)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["overlap_screen"], indent=2))


if __name__ == "__main__":
    main()
