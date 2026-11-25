# Experiment completeness and claim boundaries

The original compact engineering and public suites, and the public shift suite, have finished. This is completion of those declared computational jobs, not completion of every study proposed in the original manuscript. Counts below distinguish execution from admissible scientific evidence. Original invalidated runs and failed tuning attempts remain retained.

| Requirement | Implementation | Verified execution | Remaining work / permitted interpretation |
| --- | --- | --- | --- |
| Causal image/numerical prefixes and grouping | Implemented | Adversarial integration tests passed | Software properties for the tested cases; biological independence is a separate requirement |
| Residual encoder, two GRUs, conditional rollout | Compact and full settings implemented | Compact studies, ten full-capacity 64-pixel runs and ten original-encoder 256-pixel fine-tunes completed | See the separately versioned residual continuation; biomaterial confirmation remains unexecuted |
| Full configuration at 256 pixels | Implemented | `results/public_256_legacy_finetune_v2/summary.json`: ten completed fine-tunes; ensemble MAE 0.14747 CA / 0.16575 fixed | Actual 256-pixel training, with only eight updates per run; rate baseline 0.05152 remains better. Resolution and extra updates are confounded |
| Exact positive/hurdle mixture and gate | Implemented | Probability tests and completed trained-run evaluations | Raw predictive intervals do not imply calibrated coverage |
| EMA JEPA, invariance, morphology auxiliaries | Implemented with eligibility masks | Engineering training and morphology scoring completed | Public count/event annotations are unavailable; the public system has two eligible auxiliaries |
| Fixed primary/collapse safeguards | Implemented | Mask, gradient, and representation diagnostics retained | Noncollapse does not establish useful biological content |
| Context/global bilevel controller | Implemented | Analytic/model meta-gradient tests and compact comparisons completed | Results do not establish a broad accuracy advantage |
| Static total-label and role-matched controls | Implemented | Five seeds each in the completed original suites | Labels, update budgets, and actual elapsed times remain part of the comparison |
| Supervised CNN-GRU, numerical GRU, ConvLSTM | Implemented | Five seeds each in engineering and public suites | Compact shared scaffolds may retain unused modules |
| Persistence, constant rate, GP | Implemented | Baseline prediction artifacts for main and shift studies | Constant rate substantially outperforms CA-JEPA in the pooled public shift primary scores |
| Same-frame / latent-persistence / descriptor removal | Implemented | Original five-seed arms completed | Completed execution does not imply a favorable or confirmatory result |
| Original shuffled-descriptor control | Implemented but defective RNG isolation | Five engineering plus five public runs completed and retained | All ten are invalid for isolating descriptor association because the shuffle also changed model initialization; exclude them from valid ablation evidence |
| Corrected shuffled-descriptor replacements | Private permutation generator with initialization regression tests | Both five-seed replacement suites completed without failures | Ten corrected replacements retained separately; consolidated tables replace only the invalid original arm. See `docs/ABLATION_INVALIDATION.md` and `results/*_descriptor_corrected_v2/` |
| GradNorm-inspired / log-barrier weighting | Implemented protected-anchor variants | Original engineering/public arms completed | Neither is an exact reproduction of the source algorithm |
| Five-seed, 17-method engineering matrix | Implemented | `results/engineering_v1/summary.json`: 85/85 completed, zero failed jobs | Synthetic evidence only; five original shuffle results are invalid for their ablation claim |
| Five-seed, 17-method public matrix | Implemented | `results/public_v1/summary.json`: 85/85 completed, zero failed jobs | Acquisition-index development evidence; five original shuffle results are invalid for their ablation claim |
| Limited engineering tuning study | Implemented and attempted | `results/engineering_tuned_v1/completion.json`: 12/16 search completions and 9/10 final completions, with one failed final run retained | Incomplete/failed attempts are not successful trials; this is not broad full-capacity optimization |
| Exact five-member ensembles | Mixture-component utilities implemented | Engineering and public `ensemble_summary.json` artifacts exist | Exact mixture forecasts differ from mean seed errors; original shuffle ensembles remain invalid until explicitly replaced |
| Image dropout, absent images, blur, numerical missingness | Implemented | Completed trained-run receipts retain all declared corruption arms | Numerical dropout is not a validated laboratory-delay simulator |
| Both branches absent | Explicit forecast failure | Tests and completed evaluation arms retain failures | All-case failure denominator must remain visible |
| Past-only low-rank adaptation | Implemented | Five-seed engineering and public adaptation summaries completed | Engineering average effect is slightly negative; public average change is negligible. Acceptance does not guarantee future improvement |
| Count and presence scoring | Implemented | Engineering morphology evaluation completed; public evaluation records zero eligible labels | Poor synthetic count accuracy and no zero-count test cases limit interpretation; no substitute public counts were fabricated |
| Group-conformal thresholds | Implemented | Finite-rank and empty-group tests passed | Available public calibration sets are too small for finite nominal 90% group thresholds, and condition shift challenges exchangeability |
| Public archives and paired image/ROI processing | Implemented | All 31 archives acquired; all 31 movies admitted to canonical index-based data | Source defects, unavailable annotations, and unverified preparation independence remain explicit |
| Public physical-time reconciliation | Conflict recorded, not resolved | MDCK GigaDB parameters 14.5 min / 1.24 um conflict with CIL 15.7 min / 0.879 um; malformed parameter member retained | Executed task is acquisition index 12 to 24/36, not common elapsed hours |
| Six condition and three acquisition-prefix holdouts | Implemented and frozen | `results/public_shifts/summary.json`: 90/90 runs, nine folds, zero failures; all checkpoints/source/protocol/data hashes verified | Prefixes are proxies, not verified independent preparation batches; these remain exploratory analyses |
| Horizon-specific public shift analysis | Implemented | `results/public_shifts/horizon_analysis.json`: 28 eligible primary and 19 eligible secondary movie outcomes | DA3 + HGF at index 36 is NOT_EVALUATED; missing contours are not closure labels |
| Public full-capacity study at 64 pixels | Executed, batch size four | Ten of ten runs completed; pooled ensemble MAE 0.14102 CA / 0.15925 fixed | Four of five CA checkpoints selected in fixed-weight warm-up; pooled ensemble interval includes zero, and rate baseline is better |
| Public 128/512 resolution / broad tuning studies | Configurations only in part | No completed 128/512 comparative efficacy receipts | The separately declared 64/256 continuation does not establish all-resolution or broad tuning results |
| Historical prequential residual inputs | Standalone ledger implemented and tested | Chronology and immutability contract tests passed | Not integrated into the trained controller or evaluated empirically |
| Fixed-field tiling and area pooling | Standalone utilities implemented and tested | Coverage, reconstruction, and geometry tests passed | Not integrated into the trained encoder; learned attention and tile-aware padding behavior remain unimplemented |
| Radial cell-spread extraction | Standalone geometry helper implemented and tested | Synthetic geometry/zero-cell contracts passed | Nuclei detection, bead registration, blinded annotations, and assay validation are absent |
| Support-distance diagnostic | Standalone train-reference and selection-threshold utilities implemented | Split-isolation and full-denominator tests passed | Not integrated into the trained forecast path; no selective-support benefit or coverage guarantee |
| Prospective biomaterial 24-to-48/72-hour study | Model/endpoint specification only | No paired corpus or wet-lab execution verified | Requires data acquisition, validated endpoints, practical margin, sample-size planning, frozen protocol, and independent tests |
| Molecular activation, binding, or tissue-healing prediction | Outside evaluated endpoint | No evidence | No such claims are supported |
| Prospective material ranking / cost reduction | Not implemented as a study | Not run | Requires a separate prospective decision study after forecasting validation |

Training runs, random seeds, simulator groups, public videos, and biological preparations are different units. The main and shift studies reuse the same public corpus; they are not independent biological replications. Computational success cannot repair missing labels, invalid comparator design, uncertain timing, or absent prospective validation.

## Full-resolution residual continuation

Both declared matrices are resolved. The original 50 slots produced **42 completed runs and 8 numerical failures**. The separately corrected 40-slot matrix produced **37 completed runs and 3 numerical failures**. Thus 90 new seed slots yielded 79 completions and 11 numerical failures; infrastructure interruptions are separately recorded and are not counted as additional seeds. Original attempts and failures remain retained.

The corrected 256-pixel exact ensembles score 0.058000 MAE for residual CA, 0.068270 for matched fixed weighting and 0.042538 for the numerical residual comparator, versus 0.051518 for constant rate. `results/continuation_20261119/comparison_v3.json` binds the final comparison to its inputs and retains per-horizon errors, controller activity, common-completed-seed package comparisons and corruption outcomes. The disabled outer-loss overflow was independently reproduced and fixed; all 92 software tests passed. See `docs/CONTINUATION_PROTOCOL_20261119.md` for the architecture, matched-role, numerical, objective-package and resolution controls. These remain exploratory comparisons on the same five test movie identities, with limited update budgets and no independent biological confirmation.

## Fourier integration at 256 pixels

All **25 declared slots completed**, with zero numerical failures: five seeds each for numerical residual, raw-image CA-JEPA, composition control, fixed Fourier and learned Fourier. Infrastructure interruptions were recovered separately; one completed but unarchived control checkpoint was lost at host restart and rerun under the unchanged protocol. Its original distributions are unavailable and are not counted as retained independent evidence.

| Model | Exact ensemble movie MAE |
|---|---:|
| Numerical residual | 0.042537967 |
| Raw-image CA-JEPA | 0.057999570 |
| Composition control | 0.058040489 |
| Fixed Fourier CA-JEPA | 0.058038623 |
| Learned Fourier CA-JEPA | 0.058038612 |

Neither Fourier variant improves observed MAE over raw images or the numerical residual model. Learned versus fixed cutoffs differ by only -1.162e-08 MAE; the unadjusted tiny bootstrap contrast is not interpreted as useful prediction evidence. Baseline reruns reproduce all 80 stored distribution files and selected epochs exactly. All four image arms select the same epochs per seed.

The learned module updates, reconstructs signed bands within 6.56e-07 absolute error, changes pixels by at most 0.786%, and changes the selected latent representation by 0.908-1.658% in relative L2 norm. These are post hoc implementation diagnostics, not biological explanations. The frozen source passed 117 software tests and a full-resolution batch-four meta-gradient probe. Independent checks verified 990 ensemble quantiles and 50 explicit failure rows.

This comparison uses the same five previously examined test movies, eight eligible outcomes, one grayscale channel, and at most 80 online updates. The numerical baseline retains pooled supervised development training, metadata and availability indicators. Parameter counts do not establish equal functional expressivity of the raw-share and Fourier wrappers. No measured multi-wavelength utility, converged optimum, independent biological confirmation or finite 90% group-conformal interval is established. All final checkpoints, distributions, histories, declared contrasts and negative outcomes are retained under `results/public_256_fourier_v1/` and `results/fourier_20261119/`.
