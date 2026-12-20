#!/usr/bin/env python3
"""Admit three BBBC019 subsets for segmentation-only development transfer."""
import csv
import hashlib
import io
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image

from ca_jepa.segmentation import normalize_microscopy
from evaluate_external_future_shape import digest, write


def main():
    folder = Path("data/external/source/bbbc019_v2")
    output = Path("data_registry/bbbc019_automation_20261203")
    output.mkdir(exist_ok=False)
    with Path("data_registry/huvec_skov3_segmentation_manifest.csv").open() as handle:
        seen_training = {r["image_sha256"] for r in csv.DictReader(handle)}
    records, images, masks, alternatives, hashes, pixel_hashes = [], [], [], [], {}, set()
    for subset, expected in (("TScratch", 24), ("Melanoma", 20), ("HEK293", 12)):
        path = folder / f"{subset}.zip"
        hashes[str(path)] = digest(path)
        with zipfile.ZipFile(path) as archive:
            if archive.testzip() is not None:
                raise ValueError("Corrupt source archive")
            names = sorted(n for n in archive.namelist() if n.startswith(subset + "/images/")
                           and Path(n).suffix.lower() in (".jpg", ".tif", ".tiff", ".png"))
            if len(names) != expected:
                raise ValueError("Unexpected image inventory")
            for name in names:
                payload = archive.read(name)
                image_hash = hashlib.sha256(payload).hexdigest()
                if image_hash in seen_training:
                    raise ValueError("Exact HUVEC/SKOV3 raw-file overlap")
                truth = subset + "/manual/" + Path(name).stem + "_manual.png"
                raw = Image.open(io.BytesIO(payload)).convert("L")
                annotation = Image.open(io.BytesIO(archive.read(truth))).convert("L")
                if raw.size != annotation.size or not np.isin(np.asarray(annotation), [0, 255]).all():
                    raise ValueError("Annotation size or binary contract mismatch")
                pixhash = hashlib.sha256(np.asarray(raw).tobytes()).hexdigest()
                if pixhash in pixel_hashes:
                    raise ValueError("Duplicate decoded image")
                pixel_hashes.add(pixhash)
                gray = raw.resize((128, 128), Image.Resampling.BILINEAR)
                images.append(normalize_microscopy(np.asarray(gray)))
                # BBBC foreground is the cell population. Wound gap is black.
                mask = np.asarray(annotation.resize((128, 128), Image.Resampling.NEAREST)) == 0
                masks.append(mask)
                alternative = subset + "/reannotation/" + Path(name).stem + "_manual.png"
                has_alternative = alternative in archive.namelist()
                alternatives.append(np.asarray(Image.open(io.BytesIO(archive.read(alternative))).convert("L").resize(
                    (128, 128), Image.Resampling.NEAREST)) == 0 if has_alternative else mask)
                records.append({"subset": subset, "image": name, "mask": truth, "raw_sha256": image_hash,
                    "decoded_sha256": pixhash, "mask_sha256": hashlib.sha256(archive.read(truth)).hexdigest(),
                    "size": list(raw.size), "reannotation": alternative if has_alternative else None,
                    "reannotation_sha256": hashlib.sha256(archive.read(alternative)).hexdigest() if has_alternative else None})
    np.savez_compressed(output / "cache.npz", images=np.stack(images), masks=np.stack(masks), alternatives=np.stack(alternatives))
    write(output / "manifest.json", records)
    write(output / "receipt.json", {"created_utc": datetime.now(timezone.utc).isoformat(), "images": len(records),
        "archives": hashes, "source": "https://bbbc.broadinstitute.org/BBBC019", "license": "CC BY 3.0",
        "scope": "segmentation-only development transfer; no model tuning; not a longitudinal cohort",
        "overlap": "No exact raw-file overlap with HUVEC/SKOV3 manifest; no duplicate decoded images within 56 cases",
        "unresolved": ["biological parentage", "near-duplicate cross-dataset overlap", "forecast time and endpoint joins"],
        "mask_policy": "Primary manual masks; all archived reannotations retained as measurement sensitivity",
        "alternative_mask_count": sum(r["reannotation"] is not None for r in records),
        "artifacts": {n: digest(output / n) for n in ("cache.npz", "manifest.json")}, "source_sha256": digest(Path(__file__))})
    print({"images": len(records), "alternate_masks": sum(r["reannotation"] is not None for r in records)})


if __name__ == "__main__":
    main()
