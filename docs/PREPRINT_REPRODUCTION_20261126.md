# Reproduce the November 26 image-utility investigation

This document describes the new local review bundle. The older v4 paper and packages remain historical artifacts. All commands below start in the extracted bundle root, use a new output directory, and leave retained studies unchanged. The bundle does not need the original author's absolute paths.

## Environment

Use Python 3.11 on macOS arm64 for the tested runtime. Other platforms need a separately qualified lock and numerical-tolerance check; the lock was resolved for this platform. `requirements-tested.txt` belongs to the older work. `requirements-preprint.in` and its generated hash lock belong to this investigation.

```sh
uv venv --python python3.11 .repro-env
uv pip sync --python .repro-env/bin/python --require-hashes requirements-preprint.lock
export PYTHONPATH="$PWD/src"
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MPLCONFIGDIR="$PWD/.matplotlib-cache"
.repro-env/bin/python -m pytest -q
.repro-env/bin/python scripts/replay_preprint.py --output results/my_replay
```

The replay reloads all 60 corrected neural models and all 58 selected kernels (52 original plus six new series models). It also verifies the original study receipts and recomputes the tables from saved predictions. Numerical tolerances are 2e-6 for neural forecasts and 1e-10 for kernels. These tolerances are implementation checks, not efficacy thresholds. No outcome arrays are used as model predictors, though evaluation metadata and feature caches contain target values for auditing.

## Refit from verified causal caches

`scripts/refit_preprint.py` creates fresh directories, copies the four bound preparation inputs for each study, and executes the current equivalent runners with the supplied source. It compares all resulting clean/intervention forecasts and row metadata with the retained corrected studies. The complete run includes 60 neural refits and 8,132 kernel solves; it does not add new independent evidence or additional seeds. All three originals are preserved.

```sh
.repro-env/bin/python scripts/refit_preprint.py --output results/my_refit
```

The new series sensitivity can be rerun separately:

```sh
.repro-env/bin/python scripts/run_series_sensitivity.py --output results/my_series
```

It uses three outer filename series, two inner series, and 486 kernel solves. Prefix grouping is a sensitivity hypothesis, not a claim of verified biological parentage.

## Rebuild predictors from processed source arrays

The bundle supplies all 31 processed arrays, their original manifest and acquisition audit, the five retained teacher weights and relevant predictions, and the frozen QPI encoder. These are the missing dependencies from the earlier lightweight image supplement. Run:

```sh
.repro-env/bin/python scripts/prepare_image_rescue.py --output results/my_kernel_features
.repro-env/bin/python scripts/prepare_motion_rescue.py --output results/my_motion_features
PYTHONPATH=src:scripts .repro-env/bin/python -c 'from pathlib import Path; from run_pixel_rescue import prepare; p=Path.cwd(); prepare(p/"results/my_pixel_features",p/"results/motion_rescue_v2_20261126",p)'
```

The preparation scripts are intentionally bound to the retained upstream teacher and admitted data. The pixel preparation uses the retained motion cache; rebuilding the latter is checked separately. Fresh preparation changes receipt timestamps and source hashes; compare array values and source digests rather than requiring newly written ZIP-container bytes to match. Original predictions and source snapshots are never overwritten.

The source acquisition archives are not in this bundle. Their original URLs, expected lengths and downloaded hashes are in `data/public/source/`; `scripts/fetch_public_data.py` and `scripts/prepare_public_data.py` document reacquisition and conversion. The source publishers did not populate all remote checksums, so a local SHA match alone is not independent publisher attestation. Raw-source re-download was not repeated for this release. The 496 QPI pretraining images are also excluded; the encoder, source citation, split records and training protocol are included. Reproducing that upstream pretraining requires downloading the admitted pinned mirror. This package supports the current investigation from its processed inputs, not every earlier CA-JEPA experiment from scratch.

## Paper

```sh
.repro-env/bin/python scripts/audit_preprint_evidence.py --output results/preprint_completion_20261126
.repro-env/bin/python scripts/generate_preprint_tables.py
mkdir -p tmp/pdfs/preprint_20261126
(cd manuscript/preprint_20261126 && tectonic --keep-logs --outdir ../../tmp/pdfs/preprint_20261126 main.tex)
```

Tectonic and Poppler are system tools, not Python packages. The reviewed deliverable is under `output/pdf/`. The LaTeX source and generated result tables are included. A build can be regenerated from bundled tables without rerunning models. The original v4 source is not the new paper's entry point.

## Scope and source terms

The manuscript is an exploratory methods and mixed/negative-results draft. No public upload, independent author review, biological confirmation, or external machine reproduction is implied. The local package includes source-derived images for review; retain `DATA_ATTRIBUTION.md` and resolve the recorded per-file rights caveat before public redistribution. The repository software license does not relicense datasets. Do not put credentials, researcher correspondence, or access agreements in a public artifact.
