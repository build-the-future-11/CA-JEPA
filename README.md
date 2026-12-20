# CA-JEPA

**20 December model numerics and repository revision:** the hurdle likelihood
now avoids NaN derivatives at zero outcomes in low precision. Controller
clipping uses stable norm accumulation and reports the first invalid stage.
All 24 synthetic CPU configurations pass (102 paired updates), including
the full 6,021,391-parameter temporal model, three encoder policies, and
FP32/BF16. These checks do not establish biological efficacy or resolve the
earlier P3 failure. The unchanged frozen dispatchers reject the new source
until a successor protocol is reviewed. See the
[implementation, results, and reproduction guide](docs/REPOSITORY_READINESS_20261220.md).
CI now uses `uv.lock`; run `make check`, `make qualify-numerics`, and
`make paper-current` for the maintained verification paths.

**Consolidated development manuscript:** the
[paper](output/pdf/CA_JEPA_Consolidated_Development_20261220.pdf) now
integrates the historical area, shape, and raw-image experiments with all five
completed QPI pretraining seeds, the terminal P3 transfer failure, and the
post-freeze numerical qualification. The
[editable TeX](manuscript/evidence_20261220/main.tex),
[evidence-bound generator](scripts/build_evidence_paper.py), and
[delivery and reproduction notes](docs/PAPER_AND_CODE_DELIVERY_20261220.md)
retain the distinction between completed, failed, and unexecuted studies.
Fresh local verification passes 465 tests at 84.179% aggregate statement/branch
coverage, plus Ruff and mypy. This is a development paper: the full experimental
program remains incomplete (24 passed, 49 planned, 11 externally blocked,
and one failed ledger task). No new scientific fit or outer outcome opening
is claimed by this manuscript revision. The existing draft PR is
[PR #1](https://github.com/build-the-future-11/CA-JEPA/pull/1).

**14 December terminal P3 transfer result:** the immutable first P3.05 transfer
slot reached terminal negative execution evidence. Private Kaggle version 1
failed before training because the attached dataset was not visible at the
legacy fixed mount path. An infrastructure-only version-2 repair discovered the
single manifest matching the frozen SHA-256, admitted all 31 cache records and
five bound pretraining checkpoints, and started the frozen BF16 slot. All three
synchronized source-only rotations then failed on non-finite controller-gradient
norms after 7/6/6 completed epochs. The protocol's frozen failed-shadow rule
makes the slot and every policy ineligible, so P3.05 is `failed`: 0/240 completed
shadows, 0/80 final refits, no outer-test opening, and no policy result. The
independent retained-export validator binds all three failure receipts and
refuses downstream selection artifacts. No third same-protocol retry was launched.
The full P1.05 matrix remains resource-refused at the approved $0 spend cap:
375 shadows alone require a measured 112.329 T4 GPU-hours with contingency,
before 125 final refits.

**12 December terminal model follow-through:** private Kaggle kernel version 2
completed all five declared P3 pretraining seeds in 34m29s on Tesla T4. The
322,475,363-byte archive, five histories, ten checkpoints, transcripts, and
receipts independently reconcile 5/5 with unchanged frozen source/data inputs.
Selected validation-balanced self-supervised MSE is 0.015323 mean across seeds
(sample standard deviation 0.000165). This closes P3.03 as representation
development only; it does not establish forecasting, segmentation, biological,
or protected-confirmation efficacy. P1 now has source-attributed folds and a
source-bound 125-slot protocol; P3.04 is frozen against all five verified
pretraining checkpoints. P2.03 freezes 150 spectral slots and P5.05 freezes 75
segmentation-architecture slots against the corrected v3 physical-unit map.
The P5 DeepLab arm now binds TorchVision 0.29.2's official 46,830,571-byte
ResNet-18 IMAGENET1K_V1 weights by SHA-256 without deserialization; P0.12 and
P5.03 still block dispatch.
Those freezes do not establish efficacy. P1.04 passed only its exact-cache
compute-qualification gate after five retained failure/diagnostic versions;
version 6 reconciled both declared pilot arms on dual Tesla T4 admission. The
full P1.05 matrix remains resource-refused and ran 0/375 shadows and 0/125 final
slots. P3.05 has a qualified end-to-end dispatcher with fail-closed hash
revalidation on resume and retained-export admission, but its first private slot
is now a retained frozen-protocol failure at 0/240 completed shadows and 0/80
final refits. P2, P4, and P5 remain gated by the independent P0 baseline path.
The canonical 85-task
[model checklist](docs/MODEL_EXECUTION_CHECKLIST_20261208.md) is generated from
the conference-readiness ledger. It preserves dependency gates, failed attempts,
and external blockers; an unchecked task is not implied complete by planning text.
The [execution report](docs/MODEL_EXECUTION_REPORT_20261208.md) records the local
verification, reconciled P3 pretraining, terminal P3 transfer failure, and
remaining external gates.

**3 December raw-image automation revision:** all 12 matched segmentation fits,
13-model external/stress evaluation, and 323 tests are complete. The combined
change lowers three-seed SKOV-3 Dice from 0.6374 to 0.5549 and is not promoted.
The exact distance-transform repair gives 8.39× component acceleration with
408/408 historical arrays unchanged. [Execution report](docs/RAW_AUTOMATION_REPORT_20261203.md),
[complete revised paper](output/pdf/CA_JEPA_Raw_Automation_20261203.pdf),
[code and inference](docs/RAW_AUTOMATION_IMPLEMENTATION_20261203.md), and
[data plan](docs/RAW_AUTOMATION_DATA_PLAN_20261203.md) retain all failures and limits.
Both full-width architectures pass synthetic GPU qualification; their 36-fit
scientific matrix remains unexecuted. Independent confirmation and submission
remain open. Historical entries below retain their dated scope.
The original `.venv` became absent during closeout. The separately restored,
verified local runtime is documented in
[Run locally](output/raw_automation_20261203/RUN_LOCALLY.md).

**2 December verification follow-through:** the whole local suite and hosted
GitHub Actions both pass 296 tests at source revision
`a677d66c9b8279531f821737c7d95c25c9b410c6`; hosted aggregate
statement-plus-branch coverage is 84%. The exact hosted receipt and a sanitized
framework handoff are under `results/framework_followthrough_20261202/` and
`output/portfolio/`. This is engineering verification, not independent
scientific replication. The research remains mixed/negative and
development-only; no official SimVP/PredFormer fit, protected confirmation,
formal release or submission occurred.

**Latest execution follow-through, 1 December:** [mega-checklist](docs/PROJECT_MEGACHECKLIST_20261201.md)
now contains 152 tasks: 103 complete, 21 open and 28 external. Seven new
engineering tasks are complete; the original 49 unfinished scientific/external
requirements remain open. [Bound hybrid batch inference](docs/BOUND_HYBRID_INFERENCE.md)
replays all six historical cases within 1e-12. The full suite passes 262 tests
with 83.73% aggregate statement-plus-branch coverage. Official-model sources,
causal inputs and folds are prepared, but the full checkpoint matrix exceeds
current storage and no official-model fits ran. See the
[execution report](docs/EXECUTION_FOLLOWTHROUGH_20261201.md) and
[next-study input packet](docs/NEXT_STUDY_REVIEW_PACKET_20261201.md).
Numerical remains the default; no independent confirmation or release occurred.

**1 December completion pass:** [execution report](docs/COMPLETION_PASS_20261201.md)
and [current checklist](docs/PROJECT_MEGACHECKLIST_20261201.md): 96/145 complete,
21 open and 28 external. The clean environment and restored package pass 231
tests; all 24 regressor and 54 neural refits reproduce their arrays exactly.
The [14-page development revision](output/pdf/CA_JEPA_Development_Revision_20261201.pdf)
and [portable refit package](output/completion_20261201/research_package_v2.tar.gz)
are verified locally. Imaging stress breaks automatic completeness, including
0/6 successful cases after 64-pixel downsampling or crop/padding. Numerical stays
the default; no independent confirmation, public release or submission occurred.

**Earlier 1 December status:** [project mega-checklist](docs/PROJECT_MEGACHECKLIST_20261201.md)
and [expanded evidence report](results/research_closeout_20261201/REPORT.md).
Twenty-nine methods were compared. The reference-mask hybrid has the best observed
SKOV-3 average (0.063733), versus 0.067044 for the strongest tested non-hybrid,
but its advantage is unstable and it loses to stronger baselines in other domains.
The new v4 segmenter resolves the six-case raw-input completeness failure, while
automatic area estimation remains unfavorable. Independent confirmation and
release remain incomplete; the numerical default is unchanged.

**30 November bottleneck pass:** an automated, fail-closed prefix-mask bridge is
now implemented and executed. The selected 29,777-parameter segmenter reaches
0.5001 SKOV-3 acquisition-group Dice versus 0.2542 for a mean-mask control,
with 0.6389 closed-negative specificity and 0.6997 coverage. This is a measured
development improvement, not confirmation; independent prefix-mask review and
an untouched cohort remain required. See
`docs/BOTTLENECK_CLOSEOUT_20261130.md` and
`data_registry/segmentation_bottleneck_receipt_20261130.json`.

**Current arXiv package and future-shape result (27 November):** the frozen
parameter-free causal fallback is favorable on reused GigaDB (0.052551 versus
0.115506 numerical) and retrospective HUVEC (0.050643 versus 0.075718), but its
subsequent no-retuning SKOV-3 check is negative (0.082480 versus 0.068849).
The learned-image HUVEC transfer is also negative (0.094036). The result is
therefore mixed and development-only; numerical remains the conservative
transfer default. The 13-page paper and verified TeX source package are under
`output/pdf/` and `output/arxiv/`; see
`results/future_shape_fallback_candidate_v3_20261127/MODEL_CARD.json` and
`research_state/HANDOFF.md`. No arXiv upload has occurred.

**Current author-review paper and reproduction package (26 November):**
[11-page image-utility audit](output/pdf/CA_JEPA_Incremental_Image_Audit_20261126.pdf),
[completion ledger](docs/PREPRINT_COMPLETION_20261126.md), and
[reproduction instructions](docs/PREPRINT_REPRODUCTION_20261126.md).
Fresh hash-locked dependencies reproduced all 60 corrected neural fits and
8,132 kernel solves, with identical saved predictions and rebuilt feature arrays.
The new three-series kernel sensitivity favors the image arm, but training-mean
image replacement improves further; the overall evidence remains mixed/negative.
The paper is a local author-review draft, not a submitted or independently validated preprint.

**Image-model follow-up completed:** three new model families and 60 corrected neural
fits were evaluated. The corrected motion candidate has a small historical-test
gain (0.043831 versus 0.043995 MAE), but loses in grouped evaluation; no reliable
image advantage is established. A numerical residual candidate reaches 0.043190.
See the [diagnosis and full experiment report](results/image_improvement_20261126/REPORT.md).

**26 November development campaign completed:** all 50 valid forecast runs,
183 local tests, 25 corrected-checkpoint audits and both exported-model checks
passed. The selection-chosen image model does not establish a reliable advantage
over numerical forecasting; numerical inference remains the package default.
See the [completed execution report](docs/EVOLUTION_EXECUTION_20261126.md),
[all results](results/evolution_20261126/RESULTS.md),
[verified model ZIP](results/evolution_20261126/CA_JEPA_Development_Model_20261126_RECOVERED.zip)
and [verification receipt](results/evolution_20261126/final_verification.json).
Independent biological confirmation and the full external-data roadmap remain
incomplete. The historical studies below retain their original scope.

<!-- FOURIER_SUMMARY_START -->
**Fourier integration, 256 pixels:** Fixed-band Fourier CA-JEPA scores 0.058039 group MAE and learned-band Fourier CA-JEPA 0.058039, compared with 0.058000 for raw-image CA-JEPA, 0.058040 for the composition control and 0.042538 for numerical residual. Numerical residual has the lowest observed error among these five arms. Neither Fourier variant improves observed MAE over raw-image CA-JEPA. The frozen matrix resolved 25 slots: 25 completed and 0 failed. All 148 software tests passed. These exploratory results use five previously examined test movies, eight eligible outcomes and one grayscale channel.

- Historical Fourier paper: `output/pdf/CA_JEPA_Revised_v4.pdf`; retained archive: `output/CA_JEPA_Research_Repository_v4.zip`.
- Results: [Fourier report](results/fourier_20261119/REPORT.md), `results/fourier_20261119/comparison.json`, and retained runs in `results/public_256_fourier_v1/`.
- Model: `src/ca_jepa/spectral.py`; protocol: [Fourier comparison](docs/FOURIER_PROTOCOL_20261119.md); configuration: `configs/public_256_fourier_v1.yaml`.
- Reproduce into a fresh directory with `make fourier FOURIER_OUT=results/my_fourier_run`. The numerical baseline uses its established pooled supervised training; the four image arms have matched fitting roles and schedules.
- Multiple measured channels are supported by the composer, but actual multi-wavelength efficacy has not been tested.
<!-- FOURIER_SUMMARY_END -->

An auditable PyTorch implementation of context-adaptive joint embedding prediction for cellular image trajectories, with an editable research manuscript, actual run artifacts, and a public-data acquisition pipeline.

**Status:** the core model, repository, tests, and controlled experiments are implemented. The public scratch-assay study is a development benchmark. There is no paired longitudinal biomaterial dataset, wet-laboratory validation, or supported healing claim. See the current [evidence report](docs/EXPERIMENT_COMPLETENESS.md) and [implementation scope](docs/IMPLEMENTATION.md) before interpreting any result.

<!-- CONTINUATION_SUMMARY -->
**Retained residual follow-up at 256 pixels:** original CA MAE 0.1475; residual CA 0.0580; matched fixed 0.0683; numerical residual 0.0425; constant rate 0.0515. The numerical residual comparator has the lowest observed error in this comparison. The two declared matrices resolved 90 seed slots (79 completed, 11 numerical failures retained). All 92 software tests passed. Results reuse five test movies with eight eligible outcomes and remain exploratory.
<!-- END_CONTINUATION_SUMMARY -->

## Start here

- External-data admission and locked-evaluation plan: [docs/EXTERNAL_DATA_EXECUTION_PLAN.md](docs/EXTERNAL_DATA_EXECUTION_PLAN.md); candidate registry: `data_registry/DATASET_CATALOG.csv`.
- Executed external endpoint benchmark and negative image ablation: [docs/EXTERNAL_ENDPOINT_ABLATION_20261125.md](docs/EXTERNAL_ENDPOINT_ABLATION_20261125.md).
- Current test, coverage, lint and type-check status: [docs/CODE_QUALITY_STATUS.md](docs/CODE_QUALITY_STATUS.md).
- Retained residual paper: `output/pdf/CA_JEPA_Revised_v2.pdf`; first release: `output/pdf/CA_JEPA_Revised.pdf`; editable source: `manuscript/main.tex`.
- Original supplied paper: `reference/CA_JEPA_Methodology_original.pdf`.
- Controlled five-seed results: `results/engineering_v1/REPORT.md`.
- Public results: `results/public_v1/REPORT.md`; condition/prefix holdouts: `results/public_shifts/horizon_analysis.json`.
- Consolidated comparisons with the repaired descriptor control: `results/final_comparison/`.
- Actual full-capacity public training at 64 pixels: `results/public_full_capacity_v1/REPORT.md` (ten runs; see its warm-up-checkpoint limitation).
- Full-resolution continuation protocol: [docs/CONTINUATION_PROTOCOL_20261119.md](docs/CONTINUATION_PROTOCOL_20261119.md); corrected comparison: `results/continuation_20261119/REPORT_v3.md`.
- Final execution and limitation report: [docs/FINAL_REPORT.md](docs/FINAL_REPORT.md).
- Data audit and rights: [docs/DATA.md](docs/DATA.md).
- Mathematical corrections: [docs/METHODOLOGY_REVIEW.md](docs/METHODOLOGY_REVIEW.md).
- Reproduction rules and comparator definitions: [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md).

## Install and test

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install -e '.[dev,research]'
.venv/bin/python -m pytest -q
```

`requirements-tested.txt` records older dependency versions. The November 26 investigation uses `requirements-preprint.in` and the hash-locked `requirements-preprint.lock`; see the reproduction guide for the freshly tested environment. CI is configured in `.github/workflows/tests.yml`; the current exact hosted run receipt is `results/framework_followthrough_20261202/HOSTED_CI_RECEIPT.json`. A local receipt alone must not be generalized to later revisions. Do not copy the local `.venv` to another computer.

## Run experiments

```sh
.venv/bin/python -m ca_jepa.cli suite --config configs/engineering.yaml --output results/my_engineering_run
.venv/bin/python scripts/summarize_suite.py results/my_engineering_run
```

Use a new output directory after any code, data, or configuration change. Existing result directories are evidence records. The CLI verifies dataset content and configuration hashes before resuming and does not overwrite failed runs. `source_snapshot` directories preserve the implementation used by important suites.

The complete compact screening matrix contains 17 neural variants with five seeds, plus persistence, constant-rate and Gaussian-process comparators. It includes context/global/fixed weights, a role-matched control, fusion variants, supervised CNN-GRU/numerical-GRU/ConvLSTM, same-frame and latent-persistence controls, auxiliary/descriptor ablations, and protected gradient/log-barrier coefficient variants. Every trained model also receives input-corruption tests. The names `gradnorm` and `uncertainty` identify constrained variants described in the paper, not exact reproductions of the unrestricted original methods.

## Public assay pipeline

```sh
.venv/bin/python scripts/fetch_public_data.py --help
.venv/bin/python scripts/prepare_public_data.py --source data/public/source --output data/public/processed_index --clock index --image-size 64
.venv/bin/python scripts/audit_public_protocol.py --dataset data/public/processed_index --output protocols/my_public_index --clock-unit acquisition_index --cutoff 12 --future-checkpoints 24 36
.venv/bin/python -m ca_jepa.cli suite --config configs/public.yaml --dataset data/public/processed_index --output results/my_public_run
.venv/bin/python scripts/summarize_suite.py results/my_public_run
```

All 31 source archives total approximately 3.18 GB. Retain source attribution and do not redistribute raw data under an invented repository license. Downloads include published byte-length checks and local SHA-256 receipts. Source checksums were not populated by the publisher; matching local hashes establish integrity relative to the recorded download, not an independent publisher checksum.

**The public task uses acquisition indices, not verified common hours.** Original MDCK image-library timing/pixel metadata conflict with processed archive parameters. The index-based dataset preserves this uncertainty. The prefix ends at index 12, and targets are indices 24 and 36; the first acquired frame is index zero. Missing annotations are not treated as wound closure. Movie IDs are not confirmed independent biological preparations.

## Prediction and adaptation

```sh
.venv/bin/python scripts/predict.py --help
PYTHONPATH=results/public_full_capacity_v1/source_snapshot .venv/bin/python scripts/predict.py --checkpoint results/public_full_capacity_v1/ca_jepa/seed_11/checkpoint.pt --dataset data/public/processed_index --groups SN77_L1 --cutoff 12 --future-times 24 36 --clock-unit acquisition_index --output results/my_forecast.json
PYTHONPATH=results/engineering_v1/source_snapshot .venv/bin/python scripts/run_adaptation.py --run results/engineering_v1
```

Predictions retain the issue cutoff, target time, group identity, masks, full predictive intervals and explicit failures. Use the retained source snapshot for an existing run when the working source has evolved; new runs use the current package. Adaptation uses earlier observed windows, checks a reserved prefix segment, projects low-rank corrections, and resets between groups. Its frozen comparator gets the identical extended prefix. Acceptance on the prefix does not guarantee an improved future forecast; negative transfer is reported.

The inference `--clock-unit` labels the dataset coordinate supplied by the caller; it does not establish physical-time provenance. The bundled public example uses acquisition indices. Immutable prediction output paths must be new.

## Full-resolution residual model

The follow-up redecodes all 31 source archives at 256 pixels and preserves the original labels, clocks, masks and split roles. This is the paper's working resolution, not the camera's native resolution. The new residual model begins at the causal constant-rate forecast, then learns bounded corrections. It uses a learned stride-four image stem, a fixed component-median absolute-error score, gentler auxiliary coefficients, a normalization floor and a gradual auxiliary ramp. A separate study fine-tunes the original encoder at 256 pixels.

The frozen 50-slot comparison includes five seeds each for the revised model, matched-role fixed weights, pooled fixed weights, a numerical residual model, and an unanchored CA control; an original-objective package ablation; matched 64-pixel controls; and the original-encoder fine-tunes. New fitting/meta random generators ensure identical fitting minibatches in the matched-role comparison. Checkpoint eligibility begins after controller updates. See the protocol for exact budgets and the source-amendment record.

To reproduce the revised 256-pixel suite in a fresh output directory using its retained implementation:

```sh
PYTHONPATH=results/continuation_20261119/repair_v3/source_snapshot OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=2 .venv/bin/python -m ca_jepa.cli suite --config configs/public_256_residual_v3.yaml --dataset data/public/processed_index_256 --split-manifest results/continuation_20261119/splits.json --output results/my_residual256
.venv/bin/python scripts/summarize_suite.py results/my_residual256
```

The other corrected follow-up configurations are `public_256_original_aux_v3.yaml` and `public_64_residual_v3.yaml`; the latter requires `data/public/processed_index`. For the original-encoder fine-tune, use `public_256_legacy_finetune_v2.yaml` and its own `results/public_256_legacy_finetune_v2/source_snapshot`, because it predates the residual-source corrections. Its declared warm start uses the retained 64-pixel checkpoints and starts a new optimizer. Never rerun into a retained evidence directory after changing its source.

`scripts/analyze_continuation.py --version v3` reconstructs exact seed mixtures and all declared paired contrasts for the retained continuation. `scripts/generate_continuation_results.py` refuses partial or stale analyses before generating manuscript tables. All follow-up results on this reused test set remain exploratory. Initial parity with the rate baseline is designed into the residual model and is not evidence that its image features or controller help. The original v2 residual attempts remain retained. A disabled outer mean score caused nonfinite meta-gradients despite having a zero coefficient; the v3 source omits disabled terms before evaluating them and reruns every residual slot, including fixed controls.

## Longer training and shift studies

```sh
.venv/bin/python scripts/tune_primary.py results/engineering_v1 --output results/my_tuning
.venv/bin/python scripts/run_public_shifts.py --dataset data/public/processed_index --protocol protocols/public_index_final/audit.json --config configs/public.yaml --output results/my_shifts
```

The tuning script uses four candidates per primary method and two search seeds, evaluates selection groups only during search, and then scores five final seeds. Failed candidates remain in the ledger. Because the initial screening results were already inspected, subsequent tuning remains exploratory. The shift runner evaluates six condition holdouts and three acquisition-name-prefix holdouts. Those prefixes are proxies, not validated batch labels.

The original descriptor-shuffle arms accidentally consumed the model-initialization RNG and are invalidated for descriptor inference. Their replacements use an isolated permutation generator, the same five seeds and unchanged data/splits/budgets in `configs/engineering_descriptor_corrected_v2.yaml` and `configs/public_descriptor_corrected_v2.yaml`. Use the consolidated comparisons rather than the original shuffle scores. See [the complete invalidation record](docs/ABLATION_INVALIDATION.md).

## Repository map

| Component | Location |
|---|---|
| Residual CNN, dual recurrent states, dynamics, EMA, bounded gate/controller | `src/ca_jepa/model.py` |
| Hierarchical masked losses, collapse penalties, frozen scales | `src/ca_jepa/losses.py` |
| Differentiable bilevel update | `src/ca_jepa/meta.py` |
| Resettable low-rank prefix adaptation | `src/ca_jepa/adaptation.py` |
| Exact hurdle/lognormal mixture and ensemble evaluation | `src/ca_jepa/distributions.py` |
| Trajectories, causal prefixes, masks, grouped splits, synthetic fixture | `src/ca_jepa/data.py` |
| Training, baseline comparisons, receipts and command line | `src/ca_jepa/training.py`, `cli.py` |
| Prequential ledger, radial endpoint, exact tiling, support-monitor utilities | `src/ca_jepa/contracts.py` |
| Data acquisition, conversion, audits, inference and reports | `scripts/` |
| Frozen starting configurations | `configs/` |
| Integrated Fourier bands, channel composition and matched control | `src/ca_jepa/spectral.py` |
| Compact wound-gap segmentation, D4 consistency and abstention | `src/ca_jepa/segmentation.py` |

The full-capacity architecture is configurable with `configs/full_model.yaml`. Actual 256-pixel training receipts are retained in the continuation suites; their limited update budgets do not establish convergence or biomaterial confirmation. Independent utility tests do not mean those utilities were integrated into an already trained model. The implementation and evidence matrix enumerate the remaining gaps.

## Build the paper

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/analyze_fourier.py
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/diagnose_fourier.py
.venv/bin/python scripts/verify_fourier_quantiles.py
make paper
```

The Fourier generators require every declared slot to resolve and reject stale analysis inputs. The current result section is generated from retained JSON and distribution artifacts; the earlier continuation tables remain preserved. `make paper` writes `output/pdf/CA_JEPA_Revised_v4.pdf`. Render and inspect the PDF before distribution; the release build receipt records the actual checks. Prior manuscript sources and build scripts are retained under `reference/release_20261119_residual/`. The research branch is present on the public Git remote under draft PR review; no formal GitHub release or journal/conference submission is claimed.
