# CA-JEPA bottleneck closeout

Date: 30 November 2026.

## Verdict

The mask-generation engineering bottleneck is now executable end to end, but
the scientific confirmation bottleneck is not cleared. The repository can
train a small segmenter directly from the verified Zenodo archive, keep whole
acquisition units together, calibrate its threshold and abstention policy on
held-out HUVEC units, issue masks through a fail-closed inference command, and
preserve rejected or failed cases. It still lacks an untouched external cohort,
authoritative biological-parent mapping, independent custody, and sealed
outcomes.

The safer selected development checkpoint is v3. It reaches 0.5001 SKOV-3
acquisition-group Dice versus 0.2542 for a mean-HUVEC-mask control and 0.1151
for an empty-mask control. This is an engineering improvement, not a positive
forecasting confirmation. Its 0.639 closed-negative specificity, 0.700 coverage,
and 0.515 accepted-case group Dice are not strong enough to waive independent
mask review on a future cohort.

## What was implemented

- A 29,777-parameter two-level U-Net in `src/ca_jepa/segmentation.py`.
- Deterministic SHA-256 acquisition-group splitting; deposited frame partitions
  are not reused as if they were independent.
- Direct ZIP streaming with archive, image, COCO inventory, and dimension checks;
  the 3.68 GB deposit is never extracted to the nearly full volume.
- Explicit polygon rasterization, including multi-annotation images and labeled
  closed negatives.
- Paired D4 geometry and phase-contrast perturbations during fitting.
- Eight-view D4 prediction averaging and an equivariance-disagreement signal.
- HUVEC-only threshold, minimum-gap, uncertainty, and disagreement calibration.
- Fail-closed inference: every input becomes admitted, rejected, or failed;
  rejected candidates never enter the admitted-mask directory.
- Unit tests for group integrity, gradients, polygon rendering, empty masks,
  D4 equivariance, postprocessing, and acquisition-weighted metrics.

## Measured development runs

| Run | HUVEC validation group Dice | SKOV-3 transfer group Dice | SKOV-3 closed specificity | SKOV-3 coverage | Accepted group Dice |
|---|---:|---:|---:|---:|---:|
| v1, no domain augmentation | 0.8321 | 0.3946 | 0.4167 | 0.9279 | 0.3854 |
| v2, D4/photometric augmentation | 0.6060 | 0.5363 | 0.0000 | 0.7988 | 0.6223 |
| v3, closure-aware selected | 0.6102 | 0.5001 | 0.6389 | 0.6997 | 0.5153 |

The v2-to-v3 model-state tensors are identical across all 32 state entries.
Only the HUVEC-validation-calibrated threshold/minimum-gap contract changed.
The first inference smoke receipt preserves a parameter-name failure; the
corrected second receipt admits the same SKOV-3 sample with no failure. This
preserved failure is part of the audit trail, not evidence to delete.

Canonical compact receipt:
`data_registry/segmentation_bottleneck_receipt_20261130.json`.

Raw local receipts:

- `results/scratch_segmenter_v1_20261130/receipt.json`
- `results/scratch_segmenter_v2_augmented_20261130/receipt.json`
- `results/scratch_segmenter_v3_closure_aware_20261130/receipt.json`
- `results/scratch_segmenter_v3_inference_smoke_20261130/summary.json`
- `results/scratch_segmenter_v3_inference_smoke_v2_20261130/summary.json`

## External blockers checked

The controlled human-cell cohort at Zenodo 21031330 remains the best currently
identified confirmation candidate, but its files require institutional access
and a DTA. The controlled-cohort, porcine, and WHAD inquiry threads sent on
26 November contained no reply when rechecked on 30 November. No access,
parent mapping, or confirmation admission is therefore claimed.

Publicly accessible HUVEC/SKOV-3 data remain development-only because their
outcomes have already been inspected. The porcine dataset is a separate animal
task. Neither can be relabeled as the untouched human-cell confirmation.

## Remaining non-negotiable gates

- Obtain at least 79 recruited and 67 complete authoritative biological parents,
  or revise the power analysis before outcome access.
- Obtain data-owner confirmation of parent identity, licensing, DTA/ethics, and
  permitted computational use.
- Validate v3 masks against independently annotated causal-prefix frames from
  the new cohort; freeze any human-review policy before outcomes are opened.
- Keep outcome custody outside the model team, bind the sealed digest, and issue
  every prediction or explicit failure before one-shot evaluation.
- Do not change the paper from mixed/development-only to positive until the
  real confirmation receipt satisfies the frozen protocol.

## Reproduce into fresh paths

```sh
.venv/bin/python scripts/train_scratch_segmenter.py \
  --output results/my_scratch_segmenter \
  --epochs 10 --image-size 96 --base-channels 8 --batch-size 24

.venv/bin/python scripts/segment_scratch_images.py \
  --checkpoint results/my_scratch_segmenter/checkpoint.pt \
  --input path/to/prefix-frame.png \
  --output results/my_mask_issuance
```

Both commands refuse to overwrite an existing output directory. A trained
checkpoint remains development evidence until an independent cohort passes the
remaining gates above.
