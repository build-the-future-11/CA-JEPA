# Raw-image model and code changes

The complete experimental path is raw images → robust per-image normalization →
compact U-Net → D4 averaging → source-selected threshold and QC → automatic
areas and masks → causal mass-conserving front → 8×8 occupancy. It accepts two
prefix images and ordered times; no reference area or future image is needed.
The historical fitted numerical default remains unchanged.

## Concrete repairs and limits

- `boundary_forecast.py`: removed redundant reflected distance-transform
  padding. For an interior query, any reflected zero is at least as distant as
  its original, so the nearest original zero already gives the same distance.
  Constant masks still use explicit sentinel distances. Exact output parity was
  checked against preserved historical source on all 68 cases × six rules.
- `shape_baselines.py`: binary inputs are validated before Boolean conversion;
  fractional or nonfinite masks can no longer silently become true pixels.
- `segmentation.py`: exposes per-image loss for acquisition weighting and
  correctly describes its pixel BCE as unweighted. Historical snapshots and
  fitted checkpoints remain retained.
- `robust_segmentation.py`: equal total acquisition weight, added planar
  illumination and resolution augmentation, and an optional soft area-error
  term. The matched ablations isolate the last two factors. Small samples and
  source/target shift still limit generalization.
- `lean_front.py`: stable damped-horizon calculation, partial distance selection
  with exact fractional ties, mass-preserving geometric/uniform mixture, strict
  causal input validation, and equal-domain/acquisition source selection. Source
  cross-validation selected ordinary linear erosion: the added damping was not
  a measured improvement and is not promoted.
- `shape_audit_metrics.py`: retains failed whole cases, gives all-case MAE
  identification bounds, distinguishes mass from centered spatial discrepancy,
  and reports paired harm. These are transparent descriptive diagnostics, not
  claimed novel proper scores or calibrated uncertainty.
- `automated_forecast.py`: receipt-bound checkpoint load, raw-image processing,
  explicit rejection records, constant/normalized-constant-image rejection,
  an explicit 8-bit grayscale/RGB/opaque-RGBA input contract, and well-defined empty
  predictions for accepted closed-wound prefixes. The old numerical mapper's
  positive-initial-area restriction is not imposed on the parameter-free front.

The QC thresholds still use source validation quantiles. They do not certify
correctness. Suppressing a small predicted gap may conceal threshold uncertainty;
both raw uncertainty and suppression flags are therefore retained in new
inference/evaluation records. A separate source-designed QC study is required
before changing the deployed rejection policy. No target-fitted calibration is
introduced to improve reported transfer scores.

## Reproduce into fresh directories

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 .venv/bin/python scripts/run_raw_automation_study.py --output results/raw_repeat
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python scripts/run_lean_front_study.py --output results/front_repeat
.venv/bin/python scripts/evaluate_automation_models.py --study results/raw_repeat --output results/raw_repeat_evaluation
.venv/bin/python -m pytest -q
```

The executed study is `results/raw_automation_mps_20261203`, using `--device mps`.
The earlier CPU attempt remains in `results/raw_automation_20261203` with an
interruption receipt; it is not counted as a completed fit. MPS requires local
accelerator access. PyTorch reports a nondeterministic index-put backward
operation, so the runner uses deterministic warnings on MPS and does not promise
bitwise refits. CPU uses strict deterministic algorithms. Saved checkpoints
replay their retained CPU checks exactly; this differs from retraining parity.

Full-width official-architecture qualification is isolated in
`scripts/qualify_official_architectures.py`. It checks 162 pinned source files,
loads the original model definitions and omits only three verified-unused
PredFormer profiling imports. Its two synthetic optimizer steps are not fits,
the upstream training framework is not reproduced, and no official scientific
benchmark is claimed. Dependency versions used locally were Torch 2.15.0,
Torchvision 0.29.2, timm 1.0.22 and einops 0.8.1. Recovered third-party source is
not included in the distribution bundle; see the pinned recovery instructions.

The front study currently loads the fixed development cache by its receipt.
Evaluation binds the source-selected front in the dated study. To change any
study contract, create a new protocol and output directory rather than reuse
old receipts. The new BBBC cache builder rejects overwrite and downloads are
referenced by their official URLs in its admission receipt. Re-running it in a
restored package requires a fresh output path or a clean restoration.

Issue one experimental forecast:

```sh
.venv/bin/python scripts/predict_raw_automation.py \
  --checkpoint PATH_TO_CHECKPOINT --checkpoint-sha256 SHA256_FROM_RECEIPT \
  --images PREFIX_0.png PREFIX_24.png --times 0 24 --future 48 \
  --output results/my_case.json
```

The command refuses to overwrite an existing forecast receipt. Its output records
input/checkpoint hashes, QC and either an occupancy grid or a rejection. These
instructions do not designate the new checkpoint as an independently validated
or preferred automatic model; use the executed comparison to assess it.
