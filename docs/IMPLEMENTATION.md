# Implementation and evidence map

This repository implements the computational CA-JEPA architecture and a reproducible local experiment harness. It does not supply the proposed longitudinal HGF-TrAP experiment, a validated nuclei segmentation system, or biomaterial confirmation. The source methodology is preserved in `reference/CA_JEPA_Methodology_original.pdf`. Results must be read at their declared evidence level.

## Model configuration and parameter accounting

`src/ca_jepa/model.py` defines both capacities. The full configuration uses residual CNN widths `(32, 64, 128, 256)`, two blocks per stage, group normalization, a 128-dimensional visual state, a numerical GRU of width 64, metadata width 64, dynamics width 256, controller/gate width 32, and rank-four adapters. The compact local configuration uses widths `(8, 16)`, one block per stage, visual state 16, numerical state 12, metadata width 8, dynamics width 32, gate/controller width 16, and rank-two adapters. The latter is a distinct development capacity.

| Configuration | Total parameters, including frozen target and adapters | Initially trainable parameters |
| --- | ---: | ---: |
| Full defaults: two metadata features, no temporal context features | 5,992,174 | 3,172,142 |
| Full dataset interface: three metadata features, one context feature | 5,993,454 | 3,173,422 |
| Compact dataset interface | 16,994 | 12,202 |

Counts were obtained by instantiating the modules and summing tensor sizes, with the final comparison also checked using PyTorch's allocation-free `meta` device. Initially trainable counts include the separately optimized controller. Run receipts additionally report parameters supplied to the online optimizer. These counts are not latency, memory, or accuracy measurements. Shared-scaffold ablations can retain unused modules; their parameter total does not imply that every parameter receives a gradient.

The compact model has executed real forward, backward, one-step meta-gradient, EMA, and adaptation operations. The full layer configuration completed numerical forward/backward checks at both 32 and 256 pixels. Each check used two synthetic groups, three prefix frames, and two forecast horizons; online gradients were finite and the frozen target encoder received no gradients.

`results/full_architecture_check.json` records the 32-pixel check: 5,993,454 total parameters, 3,172,843 online optimizer parameters, 0.161 seconds elapsed, and 254,541,824 bytes of process peak resident memory on the recorded macOS execution. `results/full_architecture_256_check.json` records the 256-pixel check with the same parameter counts: 3.535 seconds elapsed and 728,776,704 bytes peak resident memory. These are single synthetic forward/backward checks, not full-capacity training, full-capacity meta-optimization, scientific efficacy, a resolution comparison, or general throughput benchmarks. The full configuration subsequently completed ten public-data training runs at 64 pixels; those separate receipts establish training, while the two numerical checks remain software evidence.

## Completed experiment status

The Fourier extension is implemented in `src/ca_jepa/spectral.py` and selected through `ModelConfig.image_encoder_type`. It wraps the existing full backbone with signed Fourier-band reconstruction, bounded channel/band recomposition and a feature projection. The composition control uses identical raw-image shares and the same added capacity. A private initialization stream preserves shared parameters and the fitting RNG; the complete wrapped encoder is included in the EMA target and differentiable meta-update. The frozen comparison is defined in `results/fourier_20261119/plan.json` and `docs/FOURIER_PROTOCOL_20261119.md`; actual completion and scientific outcomes must be read from its run receipts and final comparison.

The residual raw model used here has 6,004,686 total parameters, including the target encoder, and 3,178,459 online optimizer parameters. All composition wrappers have 6,017,112 total parameters. The control and fixed-band wrapper have 3,184,669 online parameters; learned cutoffs add three, giving 3,184,672. Each also has 579 controller parameters optimized separately. The frozen source passed 117 tests; its full-resolution batch-four probe completed an online update and a finite meta-gradient. These checks establish implementation behavior, not forecast superiority.

The public dataset has one grayscale channel. The composer accepts multiple registered measured channels and can mask individual absent channels, but the end-to-end dataset pipeline currently exposes frame-level image availability. Synthetic two-channel tests are not empirical multi-wavelength validation. Signed overlapping frequency bands reconstruct the input; they are neither orthogonal energy components nor identified biological layers. Frequencies are expressed in cycles per pixel, not nanometres or a reconciled physical length scale.

The November 19 continuation adds a separately versioned 50-slot full-resolution matrix; its current completion and results are recorded in `results/continuation_20261119/`. The original encoder is fine-tuned on genuine 256-pixel inputs. Improved variants use a learned 7-by-7 stride-four stem, the full stage widths, a causal rate prior in both branches, bounded median corrections and a revised protected objective. `docs/CONTINUATION_PROTOCOL_20261119.md` defines the matched role, numerical-only, unanchored, loss-package and resolution controls. Historical results below remain unchanged.

The residual prior is built from `raw_numerical`, which contains only the permitted prefix before standardization. It never reads target tensors. The visual residual branch is consequently no longer scalar-history-free: image-conditioned corrections are added to a shared numerical anchor. The missing-numerical path disables that anchor. The component-median training score clips its probability coordinate to [1e-6, 1-1e-6] and positive log-quantile to [-30, 30]; near these limits it is a surrogate. It is not the whole-mixture median; evaluation uses exact mixture quantiles. The numerical residual comparator retains recorded metadata and availability features, but its forecast is invariant to image pixels. Independent fit and meta random streams enforce identical fitting minibatches for matched controls. Encoder chunking preserves per-image group-normalized calculations. These behaviors are covered by the 92-test suite.

The original engineering and public main suites each completed 85/85 jobs (17 methods, five seeds), with no computational failures in their summaries. The public shift suite completed 90/90 jobs across six condition and three acquisition-prefix holdouts, comparing CA-JEPA and fixed JEPA with five seeds. The consolidated shift audit verified all 90 checkpoint, source, protocol, and dataset hashes. These initial studies use compact models; counts of runs must not be read as counts of independent biological samples. The additional `results/public_full_capacity_v1/` study completed ten full-capacity runs at 64 pixels and batch size four. Its ensemble MAE was 0.14102 for CA-JEPA versus 0.15925 fixed, with pooled descriptive interval including zero; constant rate scored 0.05152. Four of five selected CA checkpoints came from fixed-weight warm-up. The comparison cannot establish an adaptive-weighting mechanism, and capacity/batch changes after test exposure remain exploratory.

Ten original `shuffled_descriptor` results (five engineering and five public) are invalid for isolating descriptor association: the permutation consumed the global random stream before initialization. They remain completed execution records, but are excluded from valid descriptor evidence. The primary CA-JEPA versus fixed-JEPA comparison is unaffected. The private-generator correction passed initialization-isolation regression tests, and all ten replacement runs completed under `results/engineering_descriptor_corrected_v2/` and `results/public_descriptor_corrected_v2/`. Consolidated comparisons replace only that arm. The original artifacts remain retained; see `docs/ABLATION_INVALIDATION.md`.

Both original main suites have exact five-member ensemble reports. Original shuffle ensembles inherit the invalidation until explicitly replaced with completed corrected artifacts. The separate engineering tuning ledger records 12 completed search runs out of 16 planned, and nine completed final runs out of ten, with a failed final run retained. It must not be described as a complete broad optimization study.

In the public shift analysis at primary acquisition index 24, pooled condition holdouts give mean-seed MAE 0.247357 for CA-JEPA, 0.251091 for fixed JEPA, and 0.095433 for constant rate, across 28 eligible movies. Prefix holdouts give 0.295874, 0.285946, and 0.095433 respectively. The controller therefore has no broad primary advantage and substantially underperforms the simple rate baseline. At index 36 only 19 movies have reference labels; the DA3 + HGF condition has none and remains NOT_EVALUATED. The movie-level bootstrap is descriptive because preparation independence is unverified. See `results/public_shifts/horizon_analysis.json` for horizon-specific results and denominators.

## Equations mapped to executable components

| Original methodology | Implementation | Operational detail |
| --- | --- | --- |
| Equations 1-2: information set and conditional forecast | `data.make_batch`, `CAJEPA.forward` | Inputs and future target tensors are separate. Prefix timestamps must not exceed the issue cutoff, including masked rows. Every requested target time must follow the cutoff. |
| Equation 3: radial cell spread | Dataset target interface; standalone `contracts.radial_spread` | The helper computes the endpoint from supplied nuclei, bead geometry, fixed ROI, physical scale, and masks. Nuclei detection, bead registration, and a validated extraction pipeline are not supplied. The helper is not retroactively integrated into trained runs. |
| Equation 4: image encoding and temporal state | `ImageEncoder`, visual/numerical `GRUCell`s | Separate streams; the visual GRU does not consume numerical endpoint history. Each stream tracks its own last update clock. |
| Equation 5: residual latent rollout | `Dynamics` | Autonomous rollout; elapsed time is explicit. Per-sample maximal steps make forecasts independent of other samples' requested horizons. Stale states advance to the issue cutoff before future rollout. |
| Equations 6-7: EMA and future embedding prediction | `CAJEPA.update_target`, `loss_bundle` | Frozen target encoder initialized from the online encoder; no target gradients or future-image teacher forcing. |
| Equations 8-10: distribution, gate, disagreement | Model heads, `bounded_simplex`, `outcome_nll`, `distributions.py` | Positive lognormal components plus a scratch-area hurdle atom; exact absent-component exclusion, detached forecast summaries, missing-branch removal, and explicit total-evidence failure flags. |
| Equations 11-15: protected and auxiliary losses | `losses.py` | Hierarchical group averaging, fixed primary/branch/collapse coefficients, JEPA, reflection invariance, and count/event auxiliaries. Zero count remains eligible when conditional spread is undefined. |
| Equation 16: constrained auxiliary controller | `CAJEPA.auxiliary_weights` | Fixed, global-learned, and prefix-conditioned modes; availability masks determine the eligible simplex. Empty auxiliary sets contribute zero. |
| Equations 17-19: truncated bilevel update | `meta.differentiable_sgd`, `meta_step` | An attached SGD look-ahead and fixed outer score; controller-only update. Real model updates use AdamW afterward. Explicit independent-group overlap checks. |
| Equations 20-21: local adaptation | `adaptation.py`, `scripts/run_adaptation.py` | Dynamics-output low-rank matrices only; at most five steps, relative Frobenius projection, distinct reserved prefix window, reset per experiment and on exceptions. |
| Equation 22: predictive mixture | `distributions.py` | Mixture quantiles and raw moments; ensemble members are retained as mixture components. Moment matching does not replace the mixture CDF. |
| Equation 23: calibration | `metrics.group_conformal_calibrate` | Group scores and finite-sample rank include the infinity atom. This utility is not silently applied to zero scratch areas; the scratch runs report empirical hurdle intervals. |
| Equation 24: primary aggregation | `hierarchical_mean`, `training.summarize_rows` | Average within fields, specimens, then experiments. Paired bootstrap uses groups, not frames or seeds. Failed cases remain in the denominator audit. |

Raw-scale positive NLL includes the lognormal Jacobian. A scratch zero is scored through its atom and is not treated as missing. Point forecasts are numerical medians of the complete hurdle mixture; the differentiable outer surrogate uses the analytic predictive mean. Unavailable branches cannot explain tail observations or contaminate moments with `0 * infinity`.

The fixed auxiliary budget bounds the coefficient sum, not gradient norms. Training separately normalizes auxiliaries from positive fit-group warm-up losses and clips gradients. The variance/covariance penalty uses differentiable embeddings from distinct trajectories. Rank diagnostics include the feasible ceiling `min(state_width, number_of_trajectories - 1)`; a low absolute rank is not itself proof of collapse.

## Data and interface contract

Model batches contain images `[B,T,C,H,W]`, image masks, numerical history `[B,T,F]`, numerical masks, times, metadata, optional context, issue cutoffs, and requested future times. Future images/outcomes/counts exist only as loss or evaluation targets. Batch grouping includes independent group, specimen, and field identifiers. Nonfinite observed primary labels are rejected; a missing label must have a false mask.

The bundled dataset interface uses four numerical features: last observed endpoint, measurement-present flag, time since the latest observed endpoint, and image-present flag. Its three metadata features encode the public cell-line/treatment categories; temporal context is the image-availability flag. These are not measured material properties. Standardization is fitted only on development prefixes. A fixed scale of one is natural for normalized scratch area; a biomaterial deployment must explicitly configure and document its positive outcome scale and count scaling using its own development protocol.

The acquired public scratch resource does not provide compatible future cell-count annotations for this pipeline. Its count mask is false and the morphology auxiliary is disabled by eligibility. Public runs therefore test a two-auxiliary system, not the full three-auxiliary biomaterial specification. Synthetic trajectories contain synthetic count labels and can exercise all three auxiliaries without establishing biological validity.

For a biomaterial configuration (`hurdle=False`), the reported cell-presence probability is `sigmoid(presence_logit)` from the morphology task. The separate `zero_logit` parameterizes the scratch hurdle distribution. Using that untrained scratch head as a biomaterial no-cell predictor would be incorrect.

## Reproduction and forecast commands

Install the repository and use the configuration, split manifest, and immutable output directory recorded in each run. The suite refuses incompatible protocol reuse. A full result directory contains source/data hashes, exact configuration and split roles, training history, selection epoch, checkpoint hash, prediction rows, distribution arrays, and failed-run records when applicable.

The adaptation runner consumes already completed CA-JEPA checkpoints and repeats the same fixed procedure for selection, calibration, and test groups:

```bash
PYTHONPATH=src .venv/bin/python scripts/run_adaptation.py \
  --run results/engineering_v1
```

The engineering windows are fit `1 -> 2`, reserved check `2 -> 5`, and forecast `5 -> {8,10}`. Both arms re-encode the identical observations through time five. Each group audit records acceptance, skipped updates, cap, identical-prefix hash, raw predictions, and later error. The script checks that global model state equals the loaded checkpoint after every adapter reset. Public data can be supplied with `--dataset`; checkpoint/data/source hash consistency is required.

For inference on a verified trajectory directory:

```bash
PYTHONPATH=src .venv/bin/python scripts/predict.py \
  --checkpoint results/engineering_v1/ca_jepa/seed_11/checkpoint.pt \
  --dataset results/engineering_v1/dataset \
  --cutoff 5 --future-times 8 10 --output output/issued_predictions.json
```

Add `--adapt --fit-cutoff 1 --check-cutoff 2` to use only observed transitions through the forecast cutoff. The CLI writes frozen comparison rows separately when adapting, records checkpoint/source hashes and wall-clock issue time, verifies global-state preservation, and refuses to overwrite issued predictions. It loads checkpoints using `weights_only=True`, without falling back to arbitrary pickle loading. The CLI also loads the implemented ConvLSTM comparator; that comparator has no CA-JEPA adapters. Future labels need not exist to issue a forecast.

The frozen CA-JEPA, adapted CA-JEPA, and ConvLSTM inference paths each completed a two-row engineering smoke invocation with no forecast failures. Their smoke artifacts are under `tmp/predict_checks/`; they are separate from main experimental evidence.

## Standalone contracts for future integration

`src/ca_jepa/contracts.py` adds reusable, independently tested utilities. None changes the features or images used by the already trained models. A future integration needs a new source/data protocol and new training results; the existing results must not be described as evaluating these utilities.

| API | Contract | Limit |
| --- | --- | --- |
| `PrequentialLedger.issue(IssuedForecast(...))` | An issued forecast records immutable identifier, experiment, issue time, input cutoff, target time, and predicted value. Issue time cannot precede the input cutoff or reach the target time. | The caller supplies a consistent experiment clock and honest issue timestamps. This is an append-only software contract, not an external timestamp attestation. |
| `PrequentialLedger.observe(AvailableObservation(...))` | Observation records include target time and actual availability time; availability cannot precede measurement. Events are chronological per experiment, and revisions/retrospective insertions are rejected. | Measurement corrections need a separately versioned ledger. No automatic reconciliation of corrected laboratory measurements is performed. |
| `ledger.features_at(experiment_id, cutoff, max_records=8)` | Only residuals of previously issued predictions with observations available by the requested cutoff enter context. Returns signed/absolute errors, latest residual, observation age, count, and an explicit availability flag. | The representation does not infer independent evidence from a shared measurement source; it is not wired into the current controller. |
| `fixed_grid_tiles(image, tile_size)` and `validate_tile_coverage(tiles)` | Every original pixel is covered exactly once on a fixed grid. Edge padding has a separate valid mask; area weights exclude padding and sum to one. Missing, duplicate, displaced, or incorrectly masked tiles are rejected. | Images use spatial axes last. Physical registration and the fixed scientific ROI remain caller responsibilities. |
| `stitch_fixed_tiles(tiles)` and `area_weighted_pool(features, tiles)` | Stitching reconstructs the original image; pooling uses valid original area. | Pooling is a NumPy helper, not an autograd-enabled model path. Area weights alone do not prevent a CNN from responding to padding; a future encoder must respect the padding mask. |
| `radial_spread(nuclei_xy, center_xy, bead_radius, roi_bounds=..., nuclei_mask=..., boundary_mask=..., micrometers_per_unit=...)` | Coordinates and geometry use one isotropic unit. Both masks use `True` for usable nuclei. A half-open ROI includes left/top and excludes right/bottom boundaries. Only nuclei strictly outside the bead contribute. Zero eligible nuclei yield `mean_micrometers=None`, `primary_mask=False`, and an observed count of zero. | Supplied nuclei and bead geometry require independent annotation validation. The function does not track cell displacement, infer traction, or establish biological validity. |
| `SupportMonitor.fit(embeddings, group_ids, split_roles)` | Fits reference normalization and nearest-reference representation distances using only declared fit/meta groups. | Uses a diagonal standardized Euclidean distance, not a learned uncertainty model or a calibrated probability of being out of distribution. The encoder must already be frozen and prefix-safe. |
| `monitor.with_selection_threshold(embeddings, group_ids, quantile=.95)` | Uses all and only declared selection groups; takes each group's maximum distance, then a prespecified quantile. A returned frozen threshold cannot be revised. | The quantile is a diagnostic operating choice. It does not establish coverage or error guarantees, especially under condition shift. |
| `support_error_report(...)` | Reports full-denominator all-case MAE separately from selective MAE, retention, unsupported cases, and failures. Any eligible forecast failure makes all-case MAE unavailable. | Its convenience grouping is field/trajectory then experiment; use the existing hierarchical evaluator for additional specimen nesting. |

Chronology example:

```python
from ca_jepa.contracts import PrequentialLedger, IssuedForecast, AvailableObservation

ledger = PrequentialLedger()
ledger.issue(IssuedForecast("e1-t2", "e1", issued_at=1, input_cutoff=1,
                            target_time=2, value=0.7))
ledger.observe(AvailableObservation("e1", target_time=2, available_at=2.5, value=0.6))
assert not ledger.features_at("e1", cutoff=2).available
assert ledger.features_at("e1", cutoff=3).available
```

The delayed observation in this example cannot change the forecast originally issued at time one or become a feature at time two. Empty residual and evaluation sets retain explicit missingness instead of being reported as zero prediction error.

Thirteen dedicated contract tests passed, covering delayed observation availability, immutable forecasts, per-experiment clocks, exact tiling round trips, omitted/duplicate tiles, radial geometry and zero-cell labels, split-isolated support fitting, and full-denominator selective reports. They are software tests, not an evaluation of these optional features inside a trained model.

## Executed adaptation evidence

`results/engineering_v1/adaptation/` contains five completed seeds over eight selection, twelve calibration, and twelve test groups. There are 160 group-seed evaluations, but only 32 independent groups across those roles. Five seeds do not multiply biological or synthetic group counts.

On the twelve test groups, mean seed MAE was `0.1610719056` for the frozen extended-prefix model and `0.1610736979` after adaptation, a change of approximately `+0.0000017923`. All 60 test group-seed adapters passed their observed-prefix check, while 35 of those 60 later forecasts had higher group MAE. This is a tiny negative average effect on the simulator and does not support useful adaptation. The acceptance rule and correction cap do not guarantee future improvement. Complete per-seed and per-group outcomes are retained, including negative transfer.

The public adaptation summary also completed five seeds. Its test role contains five nominal videos and 25 group-seed evaluations, but only 15 group-seed pairs have future outcomes eligible for the negative-transfer comparison. Mean seed MAE changes from 0.2113728221 frozen to 0.2113722943 adapted, approximately -0.0000005279. Seven of those 15 scored pairs worsen. This negligible average change does not establish useful adaptation; unscored future labels and the nominal/scored denominators remain explicit in `results/public_v1/adaptation/summary.json`.

## Executed morphology-head evaluation

`scripts/evaluate_morphology.py` loads retained CA-JEPA and fixed-JEPA checkpoints through the matching source snapshot, checks source/data/checkpoint hashes, and scores count and presence heads without retraining or morphology-based checkpoint selection. Count predictions use `max(expm1(count_log), 0)`, an inverse-transformed point estimate, not a predictive mean. Presence uses `sigmoid(presence_logit)` and the observed event `count > 0`. Hierarchical count errors, group Brier scores, eligibility, failures, and all raw group/seed/horizon predictions are retained under `results/engineering_v1/morphology/`.

Across five seeds and twelve independent test groups, CA-JEPA's mean seed count MAE was **141.4530** (seed SD **5.2556**), versus **142.3219** (SD **4.2211**) for fixed JEPA. Actual synthetic counts ranged from 107 to 182 and averaged 146.9444. These are poor count forecasts; the presence of an auxiliary count loss did not produce a useful count model in this experiment. The evaluation used the checkpoints selected for primary endpoint accuracy and did not select a better count checkpoint after viewing these labels.

Mean seed presence Brier scores were 0.126946 for CA-JEPA and 0.130128 for fixed JEPA. All 36 eligible synthetic test count labels were positive. Event discrimination and performance on zero-cell cases therefore remain **untested**, and a constant positive-event forecast would trivially attain zero Brier error on this particular single-class test. Repeating five seeds does not add independent groups. The public scratch corpus has no eligible count/event annotations in this pipeline; its morphology evaluation is recorded as unavailable, with no substitute labels fabricated.

## Explicit gaps and limits

- No prospective HGF-TrAP paired longitudinal corpus, confirmatory sample-size calculation with an empirically justified practical margin, or biological validation has been completed by this implementation.
- The loader does not perform nuclei segmentation, bead registration, physical-resolution harmonization, or blinded annotation auditing. Standalone geometric tiling and endpoint utilities now exist, but are not integrated into the model/data loader or used in the reported experiments.
- A standalone prequential residual ledger is implemented; its output is not integrated into the controller. Reported runs use supplied context, missingness/ages, and detached predicted distribution summaries and do not evaluate the earlier-issued-error feature.
- Rich image-quality measures, material descriptors, and recorded intervention schedules must be supplied and audited by a future dataset adapter. `future_context` is an architectural hook for known plans; the current loader does not use it or verify plan-recording provenance.
- A standalone train-reference distance check and selection-only threshold utility is implemented, but is not connected to the trained forecast path. No selective-support benefit is claimed. Explicit lack-of-evidence failures are integrated and retained.
- Six public condition holdouts and three acquisition-prefix holdouts have completed. The prefix labels do not establish independent biological batches. Full-capacity training at 64 pixels is complete; the separately recorded November 19 continuation addresses actual 256-pixel training and a matched 64/256 comparison. Broad hyperparameter optimization, comparative 128/512-pixel efficacy, and confirmatory independent-batch studies remain unexecuted. The separately retained studies execute matched 64/256-pixel and 256-pixel Fourier comparisons.
- The GradNorm and uncertainty-weighting comparators are disclosed fixed-budget, protected-anchor variants rather than exact reproductions of their source algorithms.
- Exact reproducibility is checked in the current CPU environment. GPU/MPS execution, distributed training, mixed precision, and production deployment have not been validated.

At the model freeze, 30 core and independent integration checks passed, including analytic and actual meta-gradients, future-input perturbation, hierarchy, missing components, exact distribution comparisons, adapter cap/reset, and exception cleanup. The repository-wide test total is reported separately after all modules are assembled. Tests establish their stated software properties; they cannot establish scientific efficacy.
