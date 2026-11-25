# Final execution and findings

Date: 19 November 2026.

Original-encoder CA-JEPA at 256 pixels scored **0.147470** group MAE. The corrected residual CA model scored **0.058000**; the numerical-only residual model scored **0.042538**, compared with **0.051518** for constant-rate extrapolation. These are exploratory results on the same five public test movies, not independent biological confirmation.

## Actual comparisons

| Model | Input/protocol | Completed seeds | Exact ensemble group MAE |
|---|---|---:|---:|
| Original CA | public_256_legacy_finetune_v2 | 5 | 0.147470 |
| Original fixed | public_256_legacy_finetune_v2 | 5 | 0.165752 |
| Residual CA | public_256_residual_v3 | 5 | 0.058000 |
| Residual fixed, matched | public_256_residual_v3 | 5 | 0.068270 |
| Residual fixed, pooled | public_256_residual_v3 | 5 | 0.057852 |
| Numerical residual | public_256_residual_v3 | 5 | 0.042538 |
| Unanchored CA | public_256_residual_v3 | 5 | 0.152550 |
| Residual CA, original loss | public_256_original_aux_v3 | 2 | 0.048045 |
| Residual CA, 64 pixels | public_64_residual_v3 | 5 | 0.051744 |
| Residual fixed, 64 pixels | public_64_residual_v3 | 5 | 0.055202 |
| Constant rate | Unchanged numerical baseline | not applicable | 0.051518 |

The exact predictive mixture median is used; averaging seed MAEs is a different estimand. Per-movie/horizon errors, uncertainty scores, corruption tests, paired bootstrap intervals and seed histories are in `results/continuation_20261119/comparison_v3.json`. Package comparisons additionally use the common completed seeds, while all failures remain visible.

## Why the original model lost, and what changed

- The original network had to learn a trend that constant-rate extrapolation supplies directly. The new model starts from that causal numerical forecast and learns bounded corrections. The unanchored control tests this change under the same revised training package.
- Higher resolution alone did not close the original gap: the eight-update 256-pixel original-encoder fine-tunes remained substantially worse than the rate baseline. This is a limited fine-tuning result, not a convergence claim.
- Under the matched residual architecture and schedule, CA scores 0.051744 at 64 pixels versus 0.058000 at 256 pixels. More input pixels did not improve observed point accuracy under this budget; this does not establish performance after convergence.
- Selection-set difficulty differs sharply: rate MAE is 0.212846 on three selection movies but 0.051518 on five test movies. A better selection score need not produce a better test ranking here.
- Four of five earlier full-capacity 64-pixel CA checkpoints were selected during warm-up. The revised comparison requires post-warm-up selection and matches fitting minibatches through separate fit/meta random generators.
- A disabled outer mean-error term still computed an overflowing float32 log-normal mean. The failure was reproduced at a virtual scale of 35.487, then fixed by omitting disabled terms before computation. Identical virtual outputs yielded a finite score and meta-gradient after correction. Only `protected_score` changed between the original and corrected residual source snapshots.
- Survivor selection mattered: the original three completed residual CA seeds had ensemble MAE 0.050848, slightly below constant rate. Restoring all five declared seeds changes that score to 0.058000, above constant rate. The final result includes every recovered seed.
- The training package also changes the fixed component-median point score, auxiliary budget, normalizer floor, ramp and collapse coefficients. Its ablation changes these jointly; it does not isolate a single cause. Failures under the original active objective are reported as such.

## Execution and verification

- Original 50-slot continuation: **42 completed, 8 numerical failures**.
- Corrected 40-slot rerun, including every fixed control: **37 completed, 3 numerical failures**.
- Across these 90 declared new seed slots: **79 completed, 11 numerical failures**. The ten original-encoder runs are counted once.
- Two RTK wrapper crashes were separately diagnosed from macOS crash reports. A later external-drive disconnect interrupted an empty corrected numerical slot. After remount, the 15 completed corrected checkpoints and frozen source/configuration/manifest hashes were verified before resuming. Both interrupted empty training slots were retried; one wrapper crash occurred before corrected training began. Completed results and numerical failure records were not overwritten.
- **92 software tests passed** on the released frozen source. The numerical-only residual forecast is invariant to image-pixel replacement even with nonzero hurdle-head weights.
- Independent checks verified **1980 ensemble quantiles**, explicit failure unions and group MAE; maximum CDF error was 1.33e-08.
- Standalone corrected-checkpoint inference passed comparison with retained forecasts; see `inference_verification_v3.json` for the observed error and tolerance.
- The final repository audit and archive receipt provide artifact counts, checksums, retained failures and source/data/protocol bindings. Hosted CI, a remote push and journal submission are not claimed.

## Scope that remains limited

There are five test movie identities and eight eligible outcomes, with biological preparation independence unverified. Physical acquisition metadata remain inconsistent, so the public task uses indices 12 to 24/36, not common verified hours. Five calibration movies give an unbounded 90% group-conformal correction.

All 31 movies were redecoded from original images at 256 pixels; no 64-pixel frame was upscaled. The revised model uses a learned stride-four stem. The original encoder received only eight additional updates; the revised protocols allow at most 40 epochs with two updates each. Neither protocol establishes convergence, 128/512-pixel performance or a broad hyperparameter optimum.

The historical synthetic, shift, count and adaptation results remain retained, including negative findings, earlier numerical failures and invalidated original descriptor-shuffle arms. The proposed biomaterial corpus, wet-laboratory validation, validated nuclei segmentation and trained integration of every standalone utility remain absent. No molecular, healing or material-ranking claim follows.

## Deliverables

- Revised paper: `output/pdf/CA_JEPA_Revised_v2.pdf`; editable manuscript in `manuscript/`.
- Full code, processed datasets, checkpoints, predictions, logs and source snapshots: `output/CA_JEPA_Research_Repository_v2.zip`.
- Exact run results: `results/continuation_20261119/REPORT_v3.md` and `comparison_v3.json`.
- Previous release PDF, archive and manuscript sources remain retained separately.
