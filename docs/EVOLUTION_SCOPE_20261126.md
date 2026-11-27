# Scope and evidence for the evolution campaign

This maps the supplied roadmap to implemented work and actual experiments. It
does not mark the full roadmap complete. The reconciled count and final comparisons
come from `results/evolution_20261126/campaign_summary.json`; its status must be
`complete_development_only` before the 50-run campaign can be called complete.

| Roadmap component | Implemented or executed | Limit still applicable |
|---|---|---|
| Biological hierarchy | Schema v2 in `src/ca_jepa/biological.py`; namespace-aware parent and split checks | Unknown parents remain unknown; historical movie IDs are not newly certified biological units |
| Six source adapters | Source-specific role, task and metadata contracts in `src/ca_jepa/source_adapters.py`; source acquisition/parsing scripts and retained receipts | Contracts are not complete raw-data importers for unavailable controlled/porcine data |
| Actual canonical manifests | 496 QPI fields and 1,363 HUVEC/SKOV-3 frames, with content verification | Development admission does not establish independent preparations |
| WHAD acquisition and audit | Entire 12.6 GB archive verified; all 5,490 scratch TIFFs decoded and overlap-screened; masks joined | 111 black frames, 48 exact duplicate pairs, missing authoritative parent mapping and clock admission prevent forecasting admission |
| WHAD endpoint adapter | Tested cell-mask union/complement; 428 candidate measurements on 19 filename-derived sequences | No independent blinded segmentation scoring; published nominal calibration derived separately; annotation-exclusion semantics and per-file applicability unresolved |
| Endpoint descriptors | Gap area, boundary size, topology, edge texture, closure rate and interval-censored closure utilities | Texture is not validated cell density; calibrated time-to-closure forecasting and directional migration estimation were not implemented |
| Measurement sensitivity | Boundary perturbations at 1, 3 and 5 pixels for all 428 WHAD candidate masks | Geometric sensitivity bands are not empirical annotation-error estimates or confidence intervals |
| Irregular/missing observations | Prefix padding, time masks and observed-interval temporal features covered by engineering tests | The current fitted corpus still uses acquisition indices; no physical-time external performance is demonstrated |
| Evolved image mechanism | Shared static/change encoder, bounded temporal fusion, learned numerical residual anchor, bounded median correction | Architectural correction bound is not a no-harm performance guarantee |
| Anchor isolation | Image pixels, availability and image-derived context excluded from the corrected numerical path at inference | Anchor weights are jointly trained; initial contaminated attempts remain invalidated and preserved |
| Gate estimation | Development loss, role-alternating fit/meta updates and support heuristic | Shared-weight alternation is not independently refitted out-of-fold gate estimation; support is not calibrated OOD probability |
| Microscopy pretraining | One 20-epoch masked thumbnail-reconstruction fit, 448 training and 48 validation fields; exact validation reproduction | One initialization seed; no foundation-model or segmentation-accuracy claim |
| Scratch/frozen/fine-tuned comparison | Five forecast seeds per corrected bounded temporal initialization | All three use the same reused development outcomes; transfer arms share one pretraining checkpoint |
| Neural comparison matrix | 10 valid arms × 5 seeds: legacy evolved/safe, residual numerical, CNN-GRU, ConvLSTM, corrected temporal/static/numerical, frozen/fine-tuned transfer | 80-epoch caps and matched fit-update/selection budgets do not establish convergence or equal compute |
| Numerical baselines | Declared classical baseline selection and historical GP/ridge comparisons; nested acquisition-out persistence, linear, monotone linear/exponential and ridge | Mixed-effects and gradient-boosting studies were not added; the nested numerical folds differ from the five-movie neural holdout |
| Image interventions | Image removal, donor shuffling, blur, frame missingness and repeated first frame retained per forecast run | Repeated first frame also changes appearance history; no anatomical region-mask or label-randomization study was performed |
| Statistical reporting | Per-movie/per-horizon errors, failures, seed results, exact predictive mixtures, regret and descriptive paired movie bootstrap | Five reused movies/eight eligible outcomes; biological-unit confirmation and model-refitting uncertainty are not estimated |
| Calibration | Held-out development calibration movies and explicit group-conformal calculation | Five groups give an unbounded 90% simultaneous interval; no calibrated external coverage claim |
| External transfer evaluation | Existing HUVEC endpoint and negative image-descriptor studies retained | GigaDB→WHAD, WHAD→HUVEC, leave-cell-line/laboratory/dataset neural studies remain unrun |
| Sealed confirmation | Artifact-binding and single-consumption software guards, including failure consumption | Real outcome custody, access/DTA, sufficient independent units, a justified effect margin and protocol freeze remain necessary; no confirmation executed |
| Porcine extension | Separate task/animal-split contracts, official metadata and access inquiry | Images/endpoints/RNA pairing unavailable; no animal-held-out or molecular analysis executed |
| Reproducibility | Frozen sources/configs, content/checkpoint/receipt hashes, recorded environment dependency closure, final export/inference checks | Host-specific version closure is not a container image or independent clean-machine reproduction; hosted CI and energy/carbon measurement were not run |
| Additional model families | ResNet-like shared convolutional encoder, CNN-GRU, ConvLSTM and microscopy reconstruction are in the executed scope | DINO/VideoMAE, generic ImageNet initialization, neural ODE, temporal transformer, optical flow, domain normalization and molecular mechanisms remain deferred |
| Manuscript | New development report and model package are the current deliverables | Historical v4 manuscript remains historical; no new paper submission, publication or clinical claim |

Three explicitly approved inquiries were sent to the controlled-cohort, WHAD
metadata and porcine dataset contacts. Their exact drafts and Gmail send receipts
are retained under `docs/` and `data_registry/`. A sent inquiry is not approval,
data delivery or an authoritative metadata response.

## Subsequent future-shape development endpoint, 27 November 2026

The later `future_shape_benchmark_20261127` study asks a different question:
whether published prefix wound anatomy improves prediction of the future coarse
8x8 gap shape. Repeated movie-held-out development evaluation favors the anatomy
model (MAE 0.087489, IoU 0.410919) over the numerical model (MAE 0.115506, IoU
0.286676). Mean, shuffled and static-anatomy controls are retained, and all 235
forecasts replay exactly. This result does not amend the scalar-area conclusion,
does not establish independent biological confirmation, and requires prefix ROI
masks. Its final all-development candidate is packaged only for a future
custodian-held confirmation cohort.

## Frozen causal shape fallback, 27 November 2026

The learned-anatomy candidate did not transfer favorably to the retrospective
HUVEC cohort: shape MAE was 0.094036 versus 0.075718 for its frozen numerical
comparator. That negative result is retained. A separately declared,
parameter-free causal fallback then kept the last prefix wound support and
scaled occupancy with the nonincreasing exponential ratio from the last two
area observations. It reaches MAE 0.050643 on 15 HUVEC series from 11 acquisition
units and 0.052551 on the retained repeated GigaDB development forecasts. The
matched numerical MAEs are 0.075718 and 0.115506, respectively.

This supports the fallback as a frozen development candidate, not as a confirmed
scientific result. HUVEC was already examined for scalar-area development,
biological-parent independence is not established, and no blinded external
outcome custodian was used. The candidate, confirmation template, failed learned
transfer, secondary rules and all receipts are retained under the dated
`results/future_shape_*_20261127` and `results/external_*_20261127` directories.

A later no-retuning check of the frozen fallback on six SKOV-3 acquisition units
is negative: shape MAE 0.082480 versus 0.068849 for the frozen numerical
comparator, with three units improved and three harmed. The v3 candidate package
retains all three-domain evidence. This failure prevents describing the fallback
as a universal or conservative transfer default.
