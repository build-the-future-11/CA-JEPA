#!/usr/bin/env python3
"""Create a local, portable cache-refit package without raw images or correspondence."""
import argparse
import json
import shutil
import tarfile
from pathlib import Path

from evaluate_external_future_shape import digest, write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    folders = ["src", "scripts", "tests", "schemas", "configs", "protocols/future_shape_confirmation_v1",
        "results/baseline_challenge_cache_20261201", "results/baseline_challenge_20261201",
        "results/neural_shape_challenge_20261201", "results/completion_diagnostics_20261201",
        "results/confirmation_simulation_20261201", "results/future_shape_candidate_20261127",
        "results/scratch_segmenter_v4_resolution_20261201", "manuscript/development_20261201"]
    for folder in folders:
        for path in Path(folder).rglob("*"):
            if not path.is_file() or "__pycache__" in path.parts or path.suffix == ".pyc":
                continue
            destination = args.output / path
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, destination)
    for filename in ["pyproject.toml", "requirements-preprint.in", "requirements-preprint.lock",
        "docs/COMPLETION_DECISIONS_20261201.md", "docs/DEVELOPMENT_DIAGNOSTICS_20261201.md", "docs/MODEL_CARDS_20261201.md"]:
        destination = args.output / filename
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(filename, destination)
    (args.output / "REPRODUCE.md").write_text("""# Local research review package

This package supports refitting the December 1, 29-method challenge from its
verified development cache. It is a local author-review artifact, not a public
release, independent biological validation or an autonomous deployment.

## Reproduce

Use Python 3.11 and an isolated environment. Install with
`python -m pip install --require-hashes -r requirements-preprint.lock`.
Set `PYTHONPATH=src`, `OMP_NUM_THREADS=1` and `OPENBLAS_NUM_THREADS=1`.
Run `python -m pytest -q`.
Run `python scripts/run_baseline_challenge.py --output results/my_baseline_refit`.
Run `python scripts/run_neural_shape_challenge.py --output results/my_neural_refit`.
Both commands refuse to overwrite a run. Compare every array in predictions.npz
with the original baseline/neural study, not timestamps or serialization bytes.
The receipt binds every included file. A fresh same-host environment exactly
reproduced both studies; an independent host has not yet been tested.

## Sources and limits

The cache contains 68 exposed forecasts from GigaDB 100118 and Zenodo 21779854.
Original archive identifiers/hashes are in the cache receipt; its historical
absolute path records provenance and is not needed for these cache refits.
Rebuilding from raw images requires reacquisition from the original owners and
the original preparation receipts. Raw data, emails and controlled cohort data
are not included. The included source contains commands for earlier studies,
but those studies' complete artifact trees are not part of this compact package.
Only the commands above are claimed as portable here. The segmentation weights
and retained stress results are included; rerunning image stress additionally
requires the 3.68 GB verified source archive and raw bridge receipts.

Source data retain their original terms and attribution. See the manuscript
references and original source records. This package grants no new redistribution
license. Public source licensing, source-specific attribution review and any new
cohort agreement must be finalized before external distribution. No original
author affiliation, funding or institutional authority is invented.

Build the manuscript from manuscript/development_20261201 with
`tectonic main.tex`; all TeX inputs and figures use relative paths. The earlier
paper remains separately retained in the project. The revised PDF and source
archive are local author-review artifacts and have not been submitted.
""")
    manifest = {str(path.relative_to(args.output)): digest(path)
                for path in sorted(args.output.rglob("*")) if path.is_file()}
    write(args.output / "MANIFEST.json", manifest)
    archive = args.output.with_suffix(".tar.gz")
    if archive.exists():
        raise FileExistsError(archive)
    with tarfile.open(archive, "x:gz") as bundle:
        for path in sorted(args.output.rglob("*")):
            if path.is_file():
                bundle.add(path, arcname=str(path.relative_to(args.output)), recursive=False)
    write(args.output.with_suffix(".receipt.json"), {"status": "local_package_built_restore_verification_pending",
        "archive": str(archive), "sha256": digest(archive), "files": len(manifest),
        "scope": "Cache refits only; no raw-data reacquisition, independent host, public release or scientific confirmation"})
    print(json.dumps({"archive": str(archive), "files": len(manifest), "bytes": archive.stat().st_size}))


if __name__ == "__main__":
    main()
