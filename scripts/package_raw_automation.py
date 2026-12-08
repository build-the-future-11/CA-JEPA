#!/usr/bin/env python3
"""Package the completed raw-image study with compact data and verifiable evidence."""
import argparse
import hashlib
import json
import shutil
import tarfile
import zipfile
from pathlib import Path

from evaluate_external_future_shape import digest, write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    audit = json.loads(Path("results/automation_closeout_20261203/audit.json").read_text())
    if audit["status"] != "passed" or audit["completed_fits"] != 12:
        raise ValueError("A complete audited study is required")
    args.output.mkdir(parents=True, exist_ok=False)
    folders = ["src", "scripts", "tests", "schemas", "configs", "research_state",
        "protocols/future_shape_confirmation_v1",
        "results/baseline_challenge_cache_20261201", "results/baseline_challenge_20261201",
        "results/neural_shape_challenge_20261201", "results/completion_diagnostics_20261201",
        "results/confirmation_simulation_20261201", "results/future_shape_candidate_20261127",
        "results/scratch_segmenter_v4_resolution_20261201", "results/skov3_future_shape_transfer_20261127",
        "results/raw_automation_mps_20261203", "results/raw_automation_20261203",
        "results/raw_automation_cache_20261203", "results/raw_automation_evaluation_20261203",
        "results/lean_front_20261203", "results/automation_closeout_20261203",
        "results/official_qualification_20261203",
        "results/conference_ready_20261207/P0/foundation_v1",
        "data_registry/bbbc019_automation_20261203", "data_registry/cards",
        "data/external/source/bbbc019_v2", "manuscript/automation_20261203",
        "manuscript/development_20261201"]
    for folder in folders:
        for path in Path(folder).rglob("*"):
            if not path.is_file() or "__pycache__" in path.parts or path.suffix in (".pyc", ".aux"):
                continue
            if "manuscript" in path.parts and path.suffix == ".log":
                continue
            destination = args.output / path
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, destination)
    files = ["README.md", "pyproject.toml", "requirements-preprint.in", "requirements-preprint.lock",
        "docs/RAW_AUTOMATION_DATA_PLAN_20261203.md", "docs/RAW_AUTOMATION_IMPLEMENTATION_20261203.md",
        "docs/RAW_AUTOMATION_REPORT_20261203.md", "docs/OFFICIAL_VIDEO_BENCHMARK_PLAN_20261201.md",
        "docs/CONFERENCE_READY_PROJECT_PLANS_20261207.md",
        "docs/CONFERENCE_READY_EXECUTION_LEDGER_20261207.json",
        "data_registry/huvec_skov3_segmentation_manifest.csv", "data_registry/huvec_skov3_endpoint_join.csv",
        "results/portfolio_execution_20261202/official_sources_attempt02/RECOVERY.json",
        "results/conference_ready_20261207/P0/public_distribution_v1_final_audit.json",
        "output/pdf/CA_JEPA_Raw_Automation_20261203.pdf"]
    for name in files:
        destination = args.output / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(name, destination)
    # Preserve exact source members, not re-encoded images. Twelve causal images
    # suffice for every raw forecast stress and API parity audit in this revision.
    subset = args.output / "data/external/source/automation_prefixes_20261203.zip"
    bindings = json.loads(Path("results/raw_automation_evaluation_20261203/prefix_bindings.json").read_text())
    if len(bindings) != 12 or len({r["member"] for r in bindings}) != 12:
        raise ValueError("Unexpected causal image subset")
    with zipfile.ZipFile("data/external/source/huvec_skov3_21779854/dataset.zip") as source, zipfile.ZipFile(subset, "x", zipfile.ZIP_DEFLATED) as archive:
        for row in bindings:
            payload = source.read(row["member"])
            if hashlib.sha256(payload).hexdigest() != row["sha256"]:
                raise ValueError("Changed causal image")
            archive.writestr(row["member"], payload)
    (args.output / "REPRODUCE.md").write_text("""# Raw-image automation: local author-review package

This is the complete 3 December development revision, not a public release or
independent confirmation. All 12 compact fits and every scored failure are
included. The declared full-factor candidate is not promoted. Official full-width
architecture qualification is synthetic; the 36 scientific fits remain unrun.

## Environment and checks

Use Python 3.11 in an isolated environment and install `pip install -e '.[dev,research]'`.
The executed environment is recorded in the study protocol and closeout receipt.
The older requirements-preprint.lock belongs to the historical CPU package;
it is not a lock of the new Torch 2.15 MPS environment. Set `PYTHONPATH=src`,
`OMP_NUM_THREADS=1`, and `OPENBLAS_NUM_THREADS=1` for CPU replay.

```
python -m pytest -q
python -m coverage run -m pytest -q
python -m coverage report --fail-under=80
python scripts/audit_automation_study.py --raw-archive data/external/source/automation_prefixes_20261203.zip
python scripts/build_distribution.py --source . --destination ../public_distribution --policy configs/distribution_policy.json
python scripts/evaluate_automation_models.py --raw-archive data/external/source/automation_prefixes_20261203.zip --output results/my_raw_evaluation
python scripts/run_lean_front_study.py --output results/my_front_study
python scripts/run_raw_automation_study.py --verified-cache-only --output results/my_raw_refit
```

The last command runs all 12 fits. Add `--device mps` for the original accelerator
choice. MPS refits are not promised bitwise equal; checkpoint CPU replay is a
different check. The executed runner snapshot is retained inside the original
study directory. The current runner additionally supports verified-cache-only
refitting; that option does not change the training equations. Cache hashes bind
the 1,363 normalized images and masks to the original archive and manifest.
The complete 3.4 GB image archive is not required for cache refitting or these
12-image forecast replays. Rebuilding the training cache requires the original
Zenodo archive. Other historical scripts may require artifacts not bundled here.

Build the complete paper with `tectonic main.tex` from
`manuscript/automation_20261203`. Its tables are generated from retained results;
`python scripts/build_automation_paper.py` regenerates them. Compare scientific
arrays and values, not timestamps or PDF metadata. All artifact hashes are in
MANIFEST.json. Restore verification is recorded beside the archive.

## Attribution and release limits

HUVEC/SKOV-3 v2: Nycolas Mariotto and colleagues (2026), Deep Learning Instance
Segmentation for Wound Healing Assays — Annotated Image Dataset, Trained Models,
and Analysis Pipeline, https://zenodo.org/records/21779854. Images and derived
caches retain CC BY 4.0 terms (https://creativecommons.org/licenses/by/4.0/).
The twelve-image ZIP preserves
the original byte streams and member paths; caches resize and normalize images
and resize masks. BBBC019v2 images and masks retain CC BY 3.0 terms, source at
https://bbbc.broadinstitute.org/BBBC019 and Zaritsky et al., BMC Bioinformatics
14:319 (2013), https://doi.org/10.1186/1471-2105-14-319. The BBBC cache converts
cell-foreground to gap-foreground masks and resizes to 128 pixels. Original BBBC
ZIP files and 31 alternate annotations are retained. Historical GigaDB-derived
forecast caches retain their source terms and attribution in the paper and
cache receipt (GigaDB 100118); no new source-data license is granted here.

No recovered OpenSTL/PredFormer source tree, private correspondence, credential,
controlled-cohort file or environment is included. Pinned source identities and
retrieval code are retained, but PredFormer had no root license in the inspected
revision and is not redistributed. The author's code license, declarations,
independent review and any journal submission remain author responsibilities.
""")
    manifest = {str(p.relative_to(args.output)): digest(p) for p in sorted(args.output.rglob("*")) if p.is_file()}
    write(args.output / "MANIFEST.json", manifest)
    archive = args.output.with_suffix(".tar.gz")
    with tarfile.open(archive, "x:gz") as bundle:
        for path in sorted(args.output.rglob("*")):
            if path.is_file():
                bundle.add(path, arcname=str(path.relative_to(args.output)), recursive=False)
    with tarfile.open(archive, "r:gz") as bundle:
        for member in bundle.getmembers():
            if not member.isfile() or member.name == "MANIFEST.json":
                continue
            if hashlib.sha256(bundle.extractfile(member).read()).hexdigest() != manifest[member.name]:
                raise ValueError("Archive content mismatch")
    write(args.output.with_suffix(".receipt.json"), {"status": "archive_payload_verified_restore_pending",
        "sha256": digest(archive), "files": len(manifest), "bytes": archive.stat().st_size,
        "same_host": True, "independent_confirmation": False, "submitted": False})
    print(json.dumps({"archive": str(archive), "files": len(manifest), "bytes": archive.stat().st_size}))


if __name__ == "__main__":
    main()
