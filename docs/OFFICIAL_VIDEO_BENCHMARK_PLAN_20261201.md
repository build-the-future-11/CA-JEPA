# Official-model benchmark preparation

The input adapter and all 68 development cases have been prepared. **Zero
official-model fits have run. C14 remains open.** The compact neural benchmarks
are unchanged and are not substitutes for these models.

## Pinned implementations

- [OpenSTL revision eecf8a3](https://github.com/chengtan9907/OpenSTL/tree/eecf8a3078f0a178dbc7b28723da20f94ce36985): SimVP gSTA configuration with hid_S=64, hid_T=512, N_S=4 and N_T=8; constructor MLP ratio=8.
- [PredFormer revision a1493c4](https://github.com/yyyujintang/PredFormer/tree/a1493c4ade8eed740d7aed11da819e9aa7914c2d): Quadruplet TSST with dimension 256, 8 heads, head dimension 32, depth 1, Ndepth=6, patch size 8 and scale dimension 4.

Selected files were checked against the Git tree's blob digests and saved with
SHA-256 hashes in `results/remaining_work_execution_20261201/official_source_receipt.json`.
This is a source inspection, not an installed environment or execution receipt.
OpenSTL includes an Apache-2.0 license; the inspected PredFormer tree has no
root license file. Do not infer redistribution permission from public visibility.

## Shared task adaptation

Keep full published widths/depths. Adapt both models to two observed frames and
four channels at 64x64: block-averaged occupancy, supplied area fraction,
relative observation time and requested relative horizon. Do not fabricate a
ten-frame prefix. Absolute acquisition indices are not relabeled physical hours.
The same relative-time tensor is used by both families.

Score the last output slot's occupancy channel, average to the actual 8x8 target,
and clip only for reported predictions. Training uses the differentiable version
of this pooling with unclipped MSE. No intermediate future masks or labels for
auxiliary channels are fabricated. This is a new wound-task adaptation using
official architectures, not replication of their original video benchmark scores.

The executed preparation contains 62 source cases, six SKOV-3 transfer cases,
five acquisition-held-out source folds and one all-source transfer fold. All
folds passed group-separation checks and no SKOV-3 case enters fitting. Real
biological-parent independence remains unresolved. Prefix tensors and exposed
development targets are stored separately.

Use three seeds (11,23,37), both families, six folds: **36 final fits**. Proposed
equal budget: 120 epochs, batch size 16, AdamW lr=0.001, weight decay=0.0001,
zero hyperparameter-search trials, acquisition-balanced/equal-domain MSE.
Retain every seed and failure, nonzero-gradient checks, losses, final checkpoints,
issued predictions, and reload parity. Do not select epochs on SKOV-3. Model
capacity, compute and the historical numerical feature contract are not equal;
report those differences explicitly.

## Actual resource barrier and next commands

The retained FP32 SimVP checkpoints alone have a conservative **2,132,803,584-byte
lower bound**, counting only fc1/fc2 MLP weights:
`18 checkpoints × 4 bytes × 2 × 8 × (128² + 7×512²)`.
At admission the project had 2,130,141,184 bytes free. This excludes all other
SimVP weights, every PredFormer checkpoint, logs and dependencies. The full
matrix therefore cannot fit in the current project volume. Host inspection
reported 16 GiB physical memory, 44% system memory free and about 6,991 MiB swap
used; peak training memory/runtime remain unmeasured. No memory qualification is
claimed. See `official_resource_admission.json` for the exact observation.

Provide a storage destination with enough space for the full measured artifact
budget. In an isolated environment, install pinned compatible dependencies
(currently timm, einops, pytorch_lightning and fvcore are absent), verify a single
official forward/backward pass without shrinking widths, then measure actual
parameter count, peak memory, fit time and checkpoint sizes. Only admit the full
matrix after that qualification. The current preparation contains no training
runner and cannot launch the official models.

Reproduce the completed preparation with a fresh output directory:

```sh
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
  .venv/bin/python scripts/prepare_official_video_benchmark.py --output results/new_video_preparation
```
