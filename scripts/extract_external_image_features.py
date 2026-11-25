#!/usr/bin/env python3
"""Hash-check and summarize prefix images referenced by an admitted endpoint join."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import zipfile
from pathlib import Path

from ca_jepa.image_features import IMAGE_FEATURE_NAMES, extract_image_features


def referenced_images(endpoint_join: Path) -> dict[str, str]:
    references = {}
    with endpoint_join.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if row.get("join_status") != "joined" or row.get("analyzable", "").lower() != "sim":
                continue
            digest = row.get("image_sha256", "")
            path = row.get("image_path", "")
            if not digest or "!/" not in path:
                raise ValueError("Joined endpoint row lacks an immutable archive image reference")
            member = path.split("!/", 1)[1]
            if digest in references and references[digest] != member:
                raise ValueError("One image digest points to multiple archive members")
            references[digest] = member
    return references


def extract(dataset_zip: Path, references: dict[str, str]) -> dict[str, object]:
    records = {}
    with zipfile.ZipFile(dataset_zip) as archive:
        members = {item.filename for item in archive.infolist() if not item.is_dir()}
        missing = sorted(set(references.values()) - members)
        if missing:
            raise ValueError(f"Archive is missing {len(missing)} referenced image(s)")
        for expected_digest, member in sorted(references.items()):
            content = archive.read(member)
            observed_digest = hashlib.sha256(content).hexdigest()
            if observed_digest != expected_digest:
                raise ValueError(f"Image digest mismatch for {member}")
            features = extract_image_features(content)
            records[expected_digest] = {"member": member, "features": features.tolist()}
    return {
        "status": "complete",
        "source": str(dataset_zip.resolve()),
        "source_bytes": dataset_zip.stat().st_size,
        "images": len(records),
        "feature_names": list(IMAGE_FEATURE_NAMES),
        "feature_definition": "grayscale 64x64 intensity/gradient summaries and a 4x4 antialiased thumbnail",
        "records": records,
        "claim_boundary": "Deterministic prefix-image descriptors only; no learned representation or biological validation.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset_zip", type=Path)
    parser.add_argument("endpoint_join", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    references = referenced_images(args.endpoint_join)
    result = extract(args.dataset_zip, references)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"images": result["images"], "features": len(result["feature_names"])}, indent=2))


if __name__ == "__main__":
    main()
