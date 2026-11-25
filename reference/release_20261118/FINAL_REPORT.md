# CA-JEPA delivery and evidence report

Date: 18 November 2026. The supplied methodology has been revised into an executable, auditable development study. **CA-JEPA did not outperform the strongest simple baselines. The evidence does not establish adaptive-weighting superiority, and the prospective biomaterial study remains unexecuted.**

## Delivered work

- Revised, typeset paper: `output/pdf/CA_JEPA_Revised.pdf`; editable LaTeX and bibliography in `manuscript/`. The original 14-page PDF is retained in `reference/`.
- Installable PyTorch repository with residual image encoder, recurrent image/numerical states, irregular-time dynamics, EMA target encoder, exact hurdle/lognormal mixture forecasts, bounded fusion and auxiliary allocation, differentiable meta-updates, and resettable low-rank prefix adaptation.
- Seventeen neural screening variants, three numerical comparators, corruption and shift evaluations, exact five-seed ensemble evaluation, calibrated-interval supplements, explicit failure records, inference CLI, tests, and reproducibility documentation.
- All 31 published processed public-assay archives acquired and converted, with source receipts, decoding masks, local checksums, and an acquisition-index protocol. Processed trajectories and checkpoints are included in the research archive; the raw 3.18 GB archives remain in the workspace and can be reacquired by script.
- A portable ZIP with a per-file SHA-256 contents manifest; package checksum and archive-integrity result in `output/package_receipt.json`.

## Findings

The main tables below use exact five-seed mixture medians for neural models and point forecasts for simple baselines. Scores average absolute error within each eligible computational group before averaging groups. Synthetic units and normalized public wound area are distinct quantities and cannot be compared across datasets.

| Development benchmark | CA-JEPA | Fixed JEPA | Constant rate | Gaussian process |
| --- | ---: | ---: | ---: | ---: |
| Synthetic, 12 test groups | 0.15852 | 0.16285 | 0.07627 | 0.03548 |
| Public, 5 test movies / 8 eligible labels | 0.17549 | 0.17334 | 0.05152 | 0.13212 |
| Full-capacity public follow-up, same test set | 0.14102 | 0.15925 | 0.05152 | 0.13212 |

The synthetic CA-minus-fixed difference is −0.00433, with descriptive paired 95% interval [−0.01147, 0.00277]. The public pooled difference is +0.00215 [−0.01785, 0.01682]; at the first fixed checkpoint, index 24, it is +0.00612 [−0.01109, 0.01535]. None establishes a controller improvement. Public intervals describe resampling of movie IDs and cannot repair unknown shared-preparation dependence.

The full-capacity follow-up completed ten actual training runs at 64-pixel resolution. Its pooled ensemble difference is −0.01823 [−0.04187, 0.00536], while index 24 gives −0.02323 [−0.04603, −0.00219]. **Four of its five selected CA-JEPA checkpoints came from fixed-weight warm-up, before controller updates.** Thus the favorable point estimate and first-horizon contrast cannot establish an adaptive-weighting mechanism. This study also changed capacity and batch size after compact test exposure. The entire record is exploratory, and the constant-rate baseline remains much more accurate. The main compact CA checkpoints all include controller updates; 44/45 shift checkpoints do. See `results/checkpoint_selection_audit.json`.

The 90-run shift matrix also favors the simple constant-rate baseline. At index 24, mean seed error is 0.24736 for CA-JEPA versus 0.25109 fixed under condition holdout, and 0.29587 versus 0.28595 under acquisition-prefix holdout. The rate baseline scores 0.09543 for both axes. These shift values average seed-specific errors, unlike the ensemble-median table above. Each eligible movie appears once per holdout axis; neither two axes nor five seeds create additional biological replicates.

Longer synthetic training improved both primary methods but retained four failed controller search runs and one failed final controller run. Completed-only final mean seed errors were 0.06433 for four CA-JEPA seeds and 0.03769 for five fixed seeds. This is conditional-on-completion exploratory evidence, not a complete five-versus-five comparison or independent confirmation after screening.

Prefix adaptation provided no meaningful benefit: synthetic mean seed MAE changed from 0.1610719056 to 0.1610736979, with 35/60 scored pairs worse; public error changed from 0.2113728221 to 0.2113722943, with 7/15 scored pairs worse. All eligible synthetic counts were positive and count MAE was about 141 versus observed counts 107–182: the morphology head was poor, and zero-cell discrimination was not tested. Public count labels were unavailable.

Both neural models produced broad uncertainty intervals. Empirical 100% coverage in these small test sets is not evidence of calibrated 90% coverage. Five public calibration movies cannot supply a finite 90% split-conformal rank; the corresponding supplemental interval remains unbounded.

## Execution ledger

| Run family | Completed / attempted | Interpretation |
| --- | ---: | --- |
| Synthetic screening | 85 / 85 | Includes 5 invalidated original descriptor-control runs |
| Public screening | 85 / 85 | Includes 5 invalidated original descriptor-control runs |
| Public condition/prefix shifts | 90 / 90 | Nine holdouts, two methods, five seeds |
| Longer-training selection search | 12 / 16 | Four nonfinite controller failures retained |
| Longer-training final fits | 9 / 10 | One controller receipt failure retained |
| Corrected descriptor controls | 10 / 10 | Separate replacements; original records preserved |
| Full-capacity public follow-up at 64 pixels | 10 / 10 | Two methods, five seeds; four CA checkpoints selected in warm-up |

There are 301 completed non-smoke training runs, including ten invalidated original descriptor runs; 291 remain after excluding those identified invalid controls. Five additional tuning attempts failed. The 16 initial smoke runs are excluded from substantive research counts. Adaptation evaluations reuse existing fitted models and are not additional independent training runs. `output/integrity_audit.json` is the authoritative final count and checksum audit. Completed jobs are not independent scientific replications.

The final repository passed 80 tests. Standalone inference reproduced two full-model stored forecasts within 0.000001, with acquisition-index metadata. The full study's timing wrapper reported 983.47 seconds elapsed, then failed a restricted `sysctl` query after training had completed. Its peak-memory measurement is unavailable; the wrapper failure is preserved separately from the ten successful training receipts.

The original descriptor-shuffle implementation consumed the global random stream before model construction, confounding the intended descriptor intervention with initialization. The repaired path uses a private permutation generator; regression tests check unchanged model initialization and global RNG state. The original ten runs remain in `results/invalidated_runs.json`; consolidated tables in `results/final_comparison/` replace only that arm. See `docs/ABLATION_INVALIDATION.md` for the original defect and replacement provenance.

## Data and claim boundaries

All 31 public archives were processed, retaining 13 invalid image records, 9 invalid ROI records, and one unusable metadata file in the audit. Missing labels never become zero-area labels. There are 28 eligible movies at index 24 and 19 at index 36; the DA3 + HGF condition has no index-36 evaluation. Two source-checksum inconsistencies were resolved by independent redownloads, with no processed-dataset mutation.

The original image-library and processed-archive timing/pixel metadata disagree. Consequently, the executed protocol uses acquired-frame indices 12 → 24/36, with the first frame indexed zero. No common hours or micrometre interpretation is asserted. Movie IDs are computational groups; independent biological preparation IDs are unavailable. Acquisition-name prefixes are proxies rather than validated batches.

The default full architecture has 5,993,454 parameters including the EMA encoder, with 3,172,843 online parameters. It completed the ten-run public study at 64 pixels and batch size four. Compact training used 24-pixel synthetic and 64-pixel public images. A separate two-group, 256-pixel forward/backward check passed with finite online gradients and no target-encoder gradients. **That 256-pixel result is an implementation check.** Full-resolution training, comparative 128/256/512-resolution sensitivity, and integration of every standalone deployment utility into trained pipelines remain unexecuted.

No paired longitudinal biomaterial corpus, prospective preparation-block test, physical-clock assay validation, wet-laboratory experiment, material-ranking trial, or healing efficacy study was available or performed. These requirements cannot be replaced by simulated data, public scratch videos, test counts, or a model configuration. There was no remote job, hosted CI run, repository publication, journal submission, or acceptance.

## Reproduction and next admissible study

Start with `README.md` and `docs/REPRODUCIBILITY.md`. Modern suites retain their exact source snapshot, data content hash, protocol, checkpoint hashes, preprocessing, selection history, per-case predictions, distribution parameters, cutoffs, masks, and failures. Use the matching source snapshot to reproduce existing records and new output directories for changed code/configuration. The corrected controls have separate configurations and results directories.

The oldest smoke records have partial provenance; tuning receipts have provenance derived from their enclosing protocol rather than per-receipt bindings. The final audit classifies both. A final docstring correction replaced an incorrect reference to hours with dataset time units; executable model/training syntax is unchanged from the last trained source, as recorded in `results/final_source_note.json`.

The next substantive study needs genuinely paired longitudinal biomaterial measurements, reliable physical acquisition times, preparation-block identities, an annotation audit, a prespecified practical improvement margin, enough independent calibration/test groups, and appropriate compute for the full architecture. Freeze that protocol before its outcomes are exposed. A positive scientific conclusion is not justified by the current evidence; a reproducible negative development paper is.
