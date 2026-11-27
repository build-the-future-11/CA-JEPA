#!/usr/bin/env python3
"""Assemble and verify the CA-JEPA arXiv PDF and TeX-source package."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tarfile


REQUIRED = [
    "main.tex",
    "generated/conditions.tex",
    "generated/contrasts.png",
    "generated/future_shape.tex",
    "generated/historical.tex",
    "generated/horizons.tex",
    "generated/interventions.tex",
    "generated/leave_one_out.tex",
    "generated/nested.tex",
    "generated/series.tex",
]


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("manuscript/arxiv_20261127"))
    parser.add_argument("--built-pdf", type=Path, default=Path("tmp/pdfs/arxiv_20261127/main.pdf"))
    parser.add_argument("--output", type=Path, default=Path("output/arxiv"))
    args = parser.parse_args()
    source = args.source.resolve()
    built_pdf = args.built_pdf.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    stem = "CA_JEPA_Image_Shape_Audit_arXiv_20261127"
    staging = output / f"{stem}_source"
    if staging.exists():
        raise FileExistsError(staging)
    staging.mkdir()

    for name in REQUIRED:
        origin = source / name
        if not origin.is_file():
            raise FileNotFoundError(origin)
        destination = staging / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(origin, destination)
    tex = (staging / "main.tex").read_text()
    forbidden = ["/Volumes/", "\\write18", "generated/contrasts.pdf"]
    found = [value for value in forbidden if value in tex]
    if found:
        raise ValueError(f"Nonportable TeX content: {found}")
    for name in REQUIRED[1:]:
        if name.endswith(".tex") and f"\\input{{{name}}}" not in tex:
            raise ValueError(f"Packaged TeX input is not referenced: {name}")
    if "\\includegraphics[width=\\linewidth]{generated/contrasts.png}" not in tex:
        raise ValueError("Packaged figure is not referenced")

    pdf_target = output.parent / "pdf" / f"{stem}.pdf"
    pdf_target.parent.mkdir(parents=True, exist_ok=True)
    if pdf_target.exists():
        raise FileExistsError(pdf_target)
    shutil.copy2(built_pdf, pdf_target)
    if pdf_target.read_bytes()[:5] != b"%PDF-":
        raise ValueError("Built artifact is not a PDF")

    manifest = {name: digest(staging / name) for name in REQUIRED}
    (staging / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")
    archive = output / f"{stem}_source.tar.gz"
    if archive.exists():
        raise FileExistsError(archive)
    with tarfile.open(archive, "x:gz", format=tarfile.PAX_FORMAT) as bundle:
        for name in [*REQUIRED, "MANIFEST.json"]:
            bundle.add(staging / name, arcname=name, recursive=False)
    with tarfile.open(archive, "r:gz") as bundle:
        names = [member.name for member in bundle.getmembers() if member.isfile()]
        if names != [*REQUIRED, "MANIFEST.json"]:
            raise ValueError("Source archive membership changed")
        for name, expected in manifest.items():
            payload = bundle.extractfile(name).read()
            if hashlib.sha256(payload).hexdigest() != expected:
                raise ValueError(f"Source archive hash mismatch: {name}")

    notes = output / f"{stem}_SUBMISSION_NOTES.md"
    notes.write_text("""# arXiv submission notes

## Metadata

- Title: Auditing Image and Shape Information in Small-Cohort Wound Forecasting
- Author: Ryan Gomez
- Suggested primary category: cs.CV
- Suggested cross-list: cs.LG
- Optional cross-list for author review: q-bio.QM
- Comments: 13 pages, 8 tables, 1 figure. Exploratory development study with retained negative transfer results.
- License: author selection required in the arXiv submission form.

## Abstract

Microscopy records spatial structure that an area trajectory discards, but extra information and model capacity need not improve forecasting in small cohorts. We audit two endpoints in public scratch-assay data: normalized future wound area and future 8-by-8 wound-gap occupancy. For area, three repaired image families fail to beat their matched numerical controls in acquisition-grouped evaluation; a favorable filename-series sensitivity is weakened because replacing images with training-mean descriptors improves further. For shape, a nested acquisition-held-out anatomy kernel improves MAE from 0.115506 to 0.087489 on 28 GigaDB movies, but its frozen transfer to 15 HUVEC series is negative (0.094036 versus 0.075718 numerical). We preserve that failure, then declare a parameter-free causal fallback that retains the last observed wound support and projects its occupancy with a nonincreasing area ratio. The fallback reaches MAE 0.052551 on GigaDB and 0.050643 on HUVEC, but a subsequent no-retuning check on six SKOV-3 units is negative (0.082480 versus 0.068849 numerical). Thus spatial shape is predictive in some development settings, while learned and deterministic transfer remain domain-dependent. We retain failed attempts, bind forecast-level artifacts, and provide reproducible source and result packages. These are exploratory results on reused outcomes, not independent biological validation, a calibrated clinical predictor, or evidence for universal image utility.

## Upload contents and checks

Upload the `.tar.gz` source archive, not the locally compiled PDF, because TeX source is available. The archive has `main.tex` at its root, uses only relative paths, includes every generated table and the single PNG figure, and excludes logs, auxiliary files, local paths, code, data, and correspondence. The local PDF has embedded outline fonts and no JavaScript. No arXiv upload or submission has been performed.
""")
    receipt = {
        "status": "verified_arxiv_submission_package_not_submitted",
        "pdf": str(pdf_target),
        "pdf_sha256": digest(pdf_target),
        "pdf_bytes": pdf_target.stat().st_size,
        "source_archive": str(archive),
        "source_archive_sha256": digest(archive),
        "source_archive_bytes": archive.stat().st_size,
        "source_files": manifest,
        "source_members_verified": len(manifest) + 1,
        "submission_notes_sha256": digest(notes),
        "scope": "Local arXiv-ready PDF and TeX source package; no upload, endorsement, moderation, or submission is implied.",
    }
    receipt_path = output / f"{stem}_receipt.json"
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
