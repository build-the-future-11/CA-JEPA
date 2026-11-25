# Final execution and findings

## 25 November 2026 external-evidence addendum

The complete HUVEC/SKOV-3 v2 public archive is now checksum- and ZIP-verified.
All 1,363 images are content-hashed in an admissible segmentation-development
manifest. The supervised endpoint joins to immutable images for 176/187 rows;
the other 11 remain explicit rejections.

Nested leave-one-analysis-unit-out development benchmarks use 17 HUVEC units for
0/8→12, 11 HUVEC units for 0/8/12→24 and six SKOV-3 units for 0/24→48. Numerical
ridge improves the two HUVEC tasks but not SKOV-3. Adding deterministic,
SHA-verified prefix-image descriptors worsens all three observed scores. This is
mixed numerical evidence and a negative image-feature ablation. It does not
establish biological independence, image utility, prospective performance or a
confirmatory contribution. Full details and raw predictions are retained in
`docs/EXTERNAL_ENDPOINT_ABLATION_20261125.md` and the corresponding result
directories.

Date: 19 November 2026.

## Fourier integration

Fixed-band Fourier CA-JEPA scores 0.058039 group MAE and learned-band Fourier CA-JEPA 0.058039, compared with 0.058000 for raw-image CA-JEPA, 0.058040 for the composition control and 0.042538 for numerical residual. Numerical residual has the lowest observed error among these five arms. Neither Fourier variant improves observed MAE over raw-image CA-JEPA.

The frozen 25-slot comparison completed 25 runs and retained 0 failures. The raw and numerical replay checks, exact distributions, all eight evaluation conditions, paired movie contrasts, uncertainty and encoder diagnostics are retained under `results/fourier_20261119/`. The current source passes 117 tests. This does not establish multi-wavelength or biological validity.

Current deliverables: `output/pdf/CA_JEPA_Revised_v4.pdf` and `output/CA_JEPA_Research_Repository_v4.zip`. Earlier releases remain unchanged.

### What the Fourier diagnostics show

The learned wrapper changes observed pixels by at most 0.786% and the encoder representation by roughly 0.9-1.7% in relative L2 norm. Learned cutoffs stay near their initial values, and all four image arms select the same epoch per seed. Fourier is slightly worse than raw CA-JEPA and essentially matches the composition control. This supports a negative result for the executed architecture and budget, without identifying a biological cause or excluding other spectral models.

The learned-minus-fixed MAE difference is only -1.162e-08. Its unadjusted descriptive interval narrowly excludes zero, but this numerical-scale contrast on five reused movies is not treated as a useful benefit. Image absence also changes availability features and fusion branches; it does not isolate the causal effect of image pixels.

An external-drive disconnect and later host restart are documented. One completed unarchived control result lost its checkpoint/distributions; its unchanged-settings rerun is retained, and the loss remains explicit. All 25 final completed seed records are present.

## Retained residual continuation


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

## Retained residual deliverables

- Retained residual paper: `output/pdf/CA_JEPA_Revised_v2.pdf`; its editable source is preserved in `reference/release_20261119_residual/manuscript/`.
- Full code, processed datasets, checkpoints, predictions, logs and source snapshots: `output/CA_JEPA_Research_Repository_v2.zip`.
- Exact run results: `results/continuation_20261119/REPORT_v3.md` and `comparison_v3.json`.
- Previous release PDF, archive and manuscript sources remain retained separately.

The Fourier standalone-inference check initially failed its uniform absolute tolerance on an auxiliary disagreement ratio (difference 1.90735e-06). All forecast/interval values already differed by at most 8.51e-08. Fresh one- and two-thread processes reproduced the full batched outputs exactly and reproduced the differences when evaluating movies individually. The final checker keeps the 1e-06 forecast tolerance and adds relative tolerance 1e-06 only for the unbounded diagnostic ratio. The original failure, fresh-process checks and unchanged issued predictions are retained in `results/fourier_20261119/`.
