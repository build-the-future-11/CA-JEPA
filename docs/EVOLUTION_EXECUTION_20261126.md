# CA-JEPA evolution and execution, 26 November 2026

**Completed development campaign: 50/50 valid runs and verified model export.**
The final count comes from retained source/configuration/data/checkpoint-bound
receipts. The full local suite passed **183 tests**; all **25 corrected-checkpoint
audits** and both exported seed-11 inference comparisons passed. Invalidated
anchor attempts and interrupted runs remain preserved and excluded.

The corrected model combines a numerical residual anchor with static appearance,
causal frame-change features, bounded median correction and explicit missing-input
behavior. The campaign compared ten arms over five seeds, including matched
static/numerical controls, CNN-GRU, ConvLSTM and frozen/fine-tuned microscopy
transfer. One 20-epoch QPI pretraining run and the 31-acquisition nested numerical
study also completed.

| Selection-chosen model | Mean seed movie MAE | Exact five-seed mixture MAE |
|---|---:|---:|
| Scratch bounded temporal image model | 0.047442 | 0.045174 |
| Matched bounded numerical model | 0.047781 | 0.043995 |

The image-minus-numerical mean difference is −0.000338, with descriptive movie
bootstrap 95% interval [−0.009685, 0.009008]; two of five movies are harmed.
This does **not** establish a reliable image advantage. Numerical inference remains
the frozen package default. Temporal versus static imagery is also inconclusive.
Fine-tuning has a slightly lower test mean but was not selected by selection-group
MAE, so it does not replace the selected scratch initialization.

These results use **five reused movies and eight eligible outcomes**, with unresolved
biological parents. Forecast coordinates are acquisition indices, not hours.
Five calibration groups yield an unbounded 90% simultaneous group-conformal
interval. Figure panel D uses five eligible movies at index 24 and three at 36;
its lines do not estimate a paired within-movie horizon trend. Seed variation,
model-distribution coverage and the descriptive bootstrap do not establish
independent biological confirmation.

All 50 optimization histories were audited: **10,012 fitting updates**, 14 runs
reaching the 80-epoch cap, 11 selected checkpoints within five epochs of stopping,
and zero skipped meta steps. The 59,448.93 summed run seconds overlap across
workers and exclude interruptions; they are not campaign elapsed time, CPU-core
time or energy. Finite budgets do not prove convergence. Frozen transfer preserved
all 57 encoder tensors in each of five runs; all five fine-tuned encoders changed.
The five forecast seeds share one pretraining initialization.

The [verified model archive](../results/evolution_20261126/CA_JEPA_Development_Model_20261126_RECOVERED.zip)
contains the five selected image and five selected numerical checkpoints, frozen
sources, inference code, model card and reports. All 310 package files and all
311 ZIP members were verified. The archive is 221,683,493 bytes with SHA-256
`5b1796e1928d5e0a5862a8ef2586a3144dc8f2e85551b895396286e6c303e9a3`.
Both external and persistent internal copies match that digest. The final
verification rechecked 1,175 retained run artifact hashes across all 50 runs.
The internal backup holds selected checkpoints and all run records, not all raw
datasets or the other 40 checkpoints. See
`results/evolution_20261126/final_verification.json` and `delivery_locations.json`.

The [scope and evidence map](EVOLUTION_SCOPE_20261126.md) distinguishes completed
development work from blocked validation and deferred mechanisms. WHAD biological
mapping/annotation admission, controlled access/DTA and porcine downloads/endpoints
remain unresolved. Their three explicitly authorized inquiries were sent.
Cross-dataset/laboratory, animal-held-out, molecular and prospective studies are
unexecuted. This completes the admitted development campaign, **not the full
research roadmap or a submission-ready paper**.

**Anchor amendment:** the original new bounded arms allowed image-availability
flags into the numerical GRU through a feature/context path. Those runs are
retained but invalidated for the image-independent-anchor claim. The repair
removes those inputs from the learned numerical path and is covered by expanded
pixel/missingness/context invariance tests. Corrected bounded and transfer arms
run in `matrix_repaired_v2`, `transfer_frozen_v2` and `transfer_finetuned_v2`.
The legacy evolved/safe, pooled numerical, CNN-GRU and ConvLSTM runs are unaffected.
The amended campaign completed **50 valid runs**: 25 legacy, 15 repaired bounded
and 10 repaired transfer runs. The current full suite passes **183 tests**.
See `results/evolution_20261126/anchor_invalidation_and_amendment.json` and the
automatically reconciled `RESULTS.md`; original invalidated runs never count
toward these 50 slots.

## Question and endpoint

The primary question is whether causal images add predictive information beyond
observed wound-area history. Historical GigaDB experiments use normalized gap
area at acquisition indices 24 and 36, issued at index 12. These coordinates are
**not verified physical hours**. They cannot be pooled with physical-time external
cohorts without a justified clock mapping. Porcine area forecasting is a separate
animal-level task and cannot substitute for scratch-assay confirmation.

## Implemented model evolution

The existing evolved safe model now has a separately named bounded candidate.
It combines a numerical residual anchor with static appearance and causal
adjacent-frame change features. The change encoder shares the image encoder;
its projection starts at zero and its fusion gate is bounded. The bounded
candidate scales changes by observed intervals in the dataset's declared clock.

Both predictive components are centered on the same declared hurdle-mixture
median. Consequently, the **reported median**, rather than only an internal
point estimate, follows the numerical anchor plus the bounded image correction.
For each fitted member, the maximum image correction is 0.125 normalized area units under this study's
configuration (0.25 residual bound × 0.5 gate maximum). This is an architectural
bound, not a guarantee of better forecasts or lower regret. Images cannot reopen
a closed numerical hurdle. Missing images return the fitted numerical anchor;
all-input absence remains an explicit failure. This member-level correction bound
is not asserted relative to a mean numerical anchor for the five-seed predictive
mixture ensemble.

At inference, the numerical anchor excludes image availability and pixels.
Its weights are jointly optimized with the image branch during training.
Image-absence interventions return that member's anchor; comparison with the
separately fitted numerical arm is an empirical comparison, not an architectural
no-harm guarantee. Matched static
and numerical arms, the earlier safe/evolved methods, CNN-GRU and ConvLSTM are
retained. Image removal, donor-image shuffling, blur, missing frames and repeated
first-frame interventions assess dependence and robustness. Repeating a first
frame changes appearance history as well as temporal information; it is not a
perfect isolated motion intervention. The gate's support score is a heuristic,
not a calibrated out-of-distribution probability.

## Data admission

| Source | Actual role and access | Remaining limitation |
|---|---|---|
| GigaDB 100118 | 31 historical development movies; full 256px campaign and numerical nested CV | Independent preparations and physical clock unverified |
| HUVEC/SKOV-3 | Existing public endpoint/image-descriptor development results retained | Previously examined outcomes; biological parents uncertain |
| WHAD/CAMAD | Complete 12,637,595,885-byte archive acquired; publisher MD5, all member CRC and exact remote inventory match verified | All 5,490 scratch images audited; 428 candidate endpoints constructed; black frames/duplicates and parent/clock mapping require admission decisions |
| Controlled Zenodo 21031330 | Eligibility/DTA inquiry sent to Dr. Tansel Uyar with Ryan's explicit authorization | Access and agreement not granted; cohort not downloaded or evaluated |
| HF QPI subset | 496 train/validation fields downloaded at pinned revision with LFS SHA-256 verification and source CC-BY-4.0 check | Representation development only; no source test images downloaded |
| Dryad porcine | Official metadata and crop/RNA file identifiers recorded | Public download routes returned 403/401; access/endpoint inquiry sent to Hsin-ya Yang; images and endpoints not admitted |

HF revision: `ed89d1d0e2761e3fe650593fd4a87a937cfeb981` in
`einarolafsson/live-cell-segmentation-dataset`, source `qpi_phase_adherent`.
The 496 fields total 664,398,359 bytes. The duplicate screen compares them with
4,624 GigaDB/HUVEC reference images and excludes no candidate at dHash distance
four. This screen cannot prove absence of every transformed duplicate or prove
biological independence. Source attribution is preserved in the registry.

The canonical manifest records laboratory, experiment/animal, plate, well/wound,
field/frame, license, source revision, hashes, task, clock and endpoint provenance.
Unverified acquisitions remain explicitly unverified. Source-specific contracts
reject incompatible roles, parent leakage, unsupported licenses and duplicate
candidates. These contracts do **not** supply missing source metadata or replace
archive-specific parsing. Documented parents become the actual training split
key. Mixed tasks and confirmation manifests are rejected before data loading.

Actual canonical manifests now exist for all 496 admitted QPI fields and 1,363
HUVEC/SKOV-3 frames in `data_registry/canonical_20261126`. Their image contents
were reverified. Unknown laboratory/biological identities remain unresolved;
structural development admission is not independent biological validation.
Single-frame QPI records explicitly use a non-longitudinal clock.

## Frozen development matrix

`results/evolution_20261126/execution_plan.json` and `configuration.yaml` declare
8 methods × seeds 11, 23, 37, 51, 71. Each has an 80-epoch cap, four fitting
updates per epoch, batch size four, patience 20 and selection eligibility from
epoch eight. Independent fitting/meta generators preserve the declared schedule.
The pooled historical numerical residual is separately identified from the
role-matched numerical control. Meta-gradient cost differs across architectures;
these are matched update/selection budgets, not equal compute budgets.

The source used by these jobs is immutable in `frozen_source` and each suite's
`source_snapshot`. Later admission and padding improvements are not retroactively
attributed to already-running checkpoints. No changes are made in response to
development test scores during this matrix.

The primary numerical comparator is chosen by mean **selection** MAE, including
the declared numerical baselines. Final reporting includes every seed, per-horizon
and per-group errors, failure counts, image interventions, regret and descriptive
paired movie bootstrap intervals. Seed means and the exact mixture ensemble are
different estimands and are labeled separately. Five repeatedly examined movies
and eight eligible outcomes are not independent confirmation. Five calibration
groups yield an unbounded distribution-free 90% simultaneous group interval.

## Representation and numerical development

The microscopy encoder minimizes masked-input reconstruction of a 16×16
thumbnail from 256px images, with 40% patch masking for 20 epochs. Acquisition
groups separate training and validation. The best validation epoch is retained.
This is a small masked reconstruction experiment, not a pretrained foundation
model or evidence of segmentation accuracy. Frozen and fine-tuned forecasting
comparisons completed; they do not establish a reliable forecasting benefit from pretraining.

This pretraining run completed all 20 epochs in 331.1 training/evaluation seconds,
with best validation MSE 0.016378927 at epoch 19. Source grouping labels are
PC3/PNT1A for training and A2058/G361 for validation; these labels do not establish
a count of independent biological preparations. Five-seed frozen and fine-tuned
forecasting arms completed under `transfer_plan.json`, with checkpoint and
pretraining-data hashes fixed in both configurations. The five forecasting
seeds share one pretraining checkpoint; variation across pretraining seeds is
not estimated.

A post-hoc reconstruction audit reproduced the saved validation score exactly:
MSE 0.016378927 for the trained encoder/decoder, 0.019720109 for a predictor using
the mean of visible input pixels, and 0.030552862 for the training-set mean
thumbnail. The 48 validation fields and original mask seed are unchanged. These
are reconstruction diagnostics, not a new held-out forecasting study.

The final engineering suite passed 183 tests in 25.44 seconds, including the WHAD endpoint adapter and artifact-mirror regression checks. The frozen training sources are unchanged. Ruff passes on all source/tests
and the new execution scripts. These are local checks, not hosted CI or an
independent environment reproduction. Environment versions are recorded in
`results/evolution_20261126/environment.json`; energy/carbon were not measured.

The completed nested numerical study retains all 31 held-out acquisitions:
MAE 0.321865 persistence, 0.121931 linear, 0.120938 nonincreasing linear,
0.146085 nonincreasing exponential and 0.134689 nested ridge residual. These
are different folds from the five-movie matrix and must not be ranked in the
same performance table. Ridge penalties are selected in inner acquisition folds.

## Confirmation boundary and unfinished science

The confirmation evaluator binds source, configuration, checkpoint, manifest,
issued predictions and sealed-outcome hashes. It verifies complete case/parent
assignments and writes an atomic consumption marker before opening outcomes.
Failed attempts remain consumed. This is an application-level guard; a separate
custodian must hold outcome access. The owner can otherwise alter files or move
directories. No real confirmation protocol has been frozen or evaluated.

Independent-unit sample size, practical improvement margin, authoritative parent
mapping and external data access remain necessary. An access inquiry is not an
approved DTA. No institutional affiliation or signing authority was invented.
Cross-dataset, leave-laboratory, WHAD validation, animal-held-out porcine,
transcriptomic association, blinded segmentation audits and prospective
confirmation remain unexecuted. DINO/VideoMAE, optical flow, domain normalization,
additional molecular mechanisms and clinical claims are not implemented or
implied by the bounded-model work. No hosted CI or clean-machine reproduction
has been established in this execution.

## Reconciliation

Run `PYTHONPATH=src .venv/bin/python scripts/reconcile_evolution_campaign.py
results/evolution_20261126` to verify checkpoint, source, protocol and data
hash bindings and rebuild `evidence_summary.json` from actual receipts. An
incomplete matrix is labeled incomplete. Training failures remain in their
original directories. The original paper and v4 archive remain historical
artifacts until a new report and package are actually generated and verified.

`--finalize` refuses to export a model bundle unless all 50 valid declared runs
are complete and verified. It packages the selection-chosen bounded image
initialization and numerical comparator, their retained checkpoints/source, a
model card, inference script and file hashes. It does not confer external
validation or retrospectively change the original research protocol.

## Runtime interruption and recovery chronology

The following entries preserve intermediate states; the completion record above
and final verification receipt supersede all running/pending worker descriptions.

At 05:00 UTC, concurrent Python workers failed with macOS SIGBUS / mapped-file
KERN_MEMORY_ERROR reports. The external volume changed device identity from
disk5 to disk6. This is evidence of a shared runtime/storage interruption; the
physical cause is not established. It is not classified as an out-of-memory
model failure. Crash evidence and incomplete attempt directories are retained
under `results/evolution_20261126`. Twenty-four completed valid seed receipts
were preserved. The unchanged runtime, data, frozen sources and active study
were copied to internal temporary storage, where only incomplete slots restart.
Final artifacts must be copied and hash-verified back into this project before
delivery. No training, selection or numerical budget changed for recovery.

Internal disk space later fell below 1 GiB as system swap reached 7.25 GiB.
The pending extra-worker dispatcher was cancelled before transition, and the
newest fine-tuning attempt was preserved and stopped for an unchanged retry.
Three experiment workers continue. Every completed run is mirrored with
SHA-256 verification; only redundant internal checkpoint/data copies are
reclaimed. Compiled runtime libraries remain internal. These operational
interruptions are retained separately from numerical failures.

The WHAD metadata inquiry was sent to the published corresponding author with
explicit user authorization. The exact prepared inquiry and send receipt are
retained locally and excluded from the public release; this does not establish
access, grouping or a reply.

A subsequent runtime-only amendment streams and checksum-verifies every complete
raw trajectory, then retains only the already-declared prefix and future target
frames. Every predictor/target batch is byte-identical for all 31 trajectories
under both frozen source versions. Image-array retention drops from 858,259,456
to 121,896,960 bytes per worker. The original dataset content hash is recomputed
from all original arrays. This changes memory retention, not model inputs or
training budgets. Each affected receipt binds the immutable runtime-adapter
and qualification hashes; transition attempts are preserved. See
`window_runtime_amendment.json` and suite `window_equivalence.json` artifacts.

The complete verification/export path is
`PYTHONPATH=src .venv/bin/python scripts/finalize_evolution_campaign.py
results/evolution_20261126 --dataset data/public/processed_index_256`. It refuses
an incomplete campaign, audits optimization and every corrected checkpoint,
exports the selection-chosen image/numerical members, builds the scientific
figure, tests both exported seed-11 models against retained predictions, and
checks every package hash. Run it only after mirrored artifacts are complete;
existing packages are immutable and are never silently overwritten.

The porcine access/endpoint inquiry was sent to the published contact with
explicit user authorization. The prepared inquiry and send receipt are retained
locally and excluded from the public release. It asks for official accessible
downloads, pig/wound/day/RNA pairing, and wound outlines or
measurements/calibration. No access or annotations have been received, and
circular photograph crops are not treated as wound outlines.

The complete WHAD/CAMAD archive passed integrity verification at 07:54 UTC.
Its SHA-256 is `b8e2a2649058fe90b50cdfbeb8fd244a02619038fc1eb6a3495b86c4019f9bed`.
All 7,169 ZIP entries passed CRC, no unsafe or duplicate member paths were found,
and the full directory matches the earlier range-based inventory. This resolves
byte acquisition, not experiment/well identity, annotation semantics or clock
compatibility. See `data_registry/whad_archive_audit_20261126.json`.

A later disk-pressure interruption preserved the first temporal seed-71 attempt
and stopped its worker, leaving three active fits. The same seed is queued with
unchanged inputs and budgets after the pending seed partitions have allocated,
fewer than three fits remain active, and at least 1 GiB of internal space is free.
See `resource_interruption_20261126T0728Z.json`; its timestamp field records the
actual stop time. No completed seed was discarded or retrained.

The WHAD structural audit resolved 5,490 genuine scratch TIFFs, excluding Apple
metadata, and 1,205 binary PNG masks joined to 428 source images: 428 main-cell
masks and 777 detached-cell masks. Filename parsing yields 214 acquisition
sequences, not 214 independent experiments. Among 428 deterministic first/last
image samples, 111 are constant; none contain DateTime or ImageDescription tags.
These are retained quality flags, not automatic exclusions or clock evidence.

The authors' paper (DOI 10.1109/IEEEDATA.2024.3481394, WHAD Records section)
identifies white pixels as cells and suffix `_Cyy` as detached-cell annotations.
The new `whad_gap_mask` adapter unions main and detached cell masks and takes
the complement for a candidate empty-gap mask. It rejects missing main masks,
nonbinary input and mismatched dimensions. This conversion is tested separately
and never changes frozen GigaDB training snapshots or their completed weights.

Actual WHAD endpoint construction completed for all 428 annotated frames
(315 MCF10A, 113 MCF7) across 19 filename-derived sequences. Every main and
detached mask was hash-verified before union/complement conversion; image/mask
dimensions match, and none of these annotated source images is constant. The
measurements include gap fraction, topology and image texture. They remain
candidate measurements with no physical calibration, biological-parent or
clock admission. A deterministic twelve-panel overlay was visually inspected;
this is not blinded segmentation scoring. See
`data_registry/whad_endpoint_audit_20261126/{summary.json,endpoints.json,annotation_contact_sheet.png}`.
No WHAD model fit or forecast evaluation has been run.

The original GigaDB data note describes replicated experiments (4–6 per
condition), and its Table 2 names the acquisition movies. That source statement
is retained; the current manifest does not separately resolve preparation/day/
plate/well relationships. Development reuse is the decisive reason this campaign
is not confirmation. The updated catalog preserves the article's associated-data
CC0 statement together with original CIL CC BY 3.0 attribution and per-file caveats.

At 08:28 UTC, legacy temporal seed 51 completed and its checkpoint was verified.
The worker stopped at that boundary; its seed-71 transition was preserved.
The remaining phase uses at most two concurrent fits after host swap approached
8 GiB. Safe and fine-tuned partitions retain their assigned seeds; the two final
temporal seed-71 runs follow through `two_worker_tail.py`. Inputs, sources and
fitting/selection budgets are unchanged. This scheduling amendment avoids
discarding either of the two currently fitting seeds.

A separate endpoint-sensitivity audit reconstructed all 428 WHAD gap masks
from their verified source annotations and perturbed their in-frame boundaries
by Euclidean radii of 1, 3 and 5 pixels. Every geometric band contains the original
area and expands monotonically with radius. These are explicit diagnostic
perturbations, not estimated annotation error, physical distances or confidence
intervals. They do not quantify missing annotations or annotator bias. Source
snapshots and hashes are retained with the endpoint audit.

The full WHAD image audit completed on all 5,490 scratch-assay TIFFs, with no
decode/format failures. It found 111 entirely black images and 48 nonconstant
exact-pixel duplicate pairs (96 members) across the MCF7 p4/p5 directories. The
5,120-reference GigaDB/HUVEC/QPI screen found one dHash candidate, with no exact
raw-byte or comparison-pixel match. Visual inspection showed distinct cellular
detail and wound boundaries in that cross-source candidate; shared vertical
scratch geometry is a plausible hash collision. No automatic exclusion or
biological identity was inferred. The full-resolution duplicate example has
zero pixel difference. All flags, audit source snapshots and the review figure
are retained in `data_registry/whad_image_audit_20261126`. Any future split must
keep duplicate-connected acquisitions together and address unusable frames
under a declared policy before evaluation. These checks do not supply missing
well/experiment metadata or admit WHAD forecasting.

The fit/meta schedule alternates role blocks across epochs with shared weights.
It is not an independently refitted out-of-fold gate estimator; the architecture
diagram now uses the precise label “development-trained bounded gate.”

A subsequent source check located the publication's dataset-wide WHAD nominal
calibration: 0.454 µm per pixel on each axis and hourly imaging over 48 or 72
hours. `published_calibration.json` records the source sections. A separate,
hash-bound derivation applies that nominal spacing to all 428 candidate areas
without overwriting the original uncalibrated measurements. Applicability to
each acquisition and the file/time mapping remain unresolved. The paper also
describes excluded incomplete cells and distant empty regions; the validity of
a union/complement endpoint depends on resolving those annotation semantics.
A binary mask cannot by itself establish a separate excluded/void region.
These source facts refine the earlier calibration-pending statements; they do
not admit WHAD outcomes or change the GigaDB acquisition-index clock.

At 09:26 UTC the fifth fine-tuned transfer run completed, bringing the retained
valid count to 46. Legacy safe seed 51 then failed while saving its selected
checkpoint; the concurrent artifact mirror reported OS error 28 (no space left
on the internal device). The incomplete 17.6 MB checkpoint and all operational
logs were hash-preserved and excluded from the campaign. That seed must restart;
its in-memory history and complete weights were not durably retained.
The remaining four slots now use a single-worker queue with direct-to-project
run artifact directories and the unchanged internal runtime/frozen sources.
The mirror was replaced with a same-file-safe verifier. The original failed
queue and finalizer records remain retained; `final_four_serial.json` and
`finalization_worker_v2.json` are the active recovery states. No epoch, seed,
selection or input budget changed. This phase waits for at least 1.5 GiB
internal disk headroom before launching each fit.

At 10:00 UTC, the safe seed-51 retry completed and verified, raising the count
to 47. While the original scheduler waited for disk capacity, it was paused
and checked to have no training child. A fresh comparison verified all 23,199
non-bytecode files in the internal runtime against the retained project copy
(878,111,961 bytes). The project runtime passed imports and model construction
before the task-created duplicate was removed; disposable bytecode caches were
also reclaimed. Observed recovery was 1,032,626,176 bytes, with 2.10 GiB free.
The original scheduler resumed and started safe seed 71 under its unchanged
1.5 GiB admission threshold. Runtime access now follows an internal symlink to
the verified project environment. No active fit was moved, and no source,
dataset, seed, training or selection budget changed. The verification and
cleanup receipts are `runtime_consolidation_verification_20261126T1002Z.json`
and `runtime_consolidation_receipt.json`. An earlier consolidation attempt was
cancelled when a fit started; its runtime and scheduler claim were restored,
with no files deleted (`runtime_reclamation_cancelled.json`).

After safe seed 71 completed, 48/50 runs were retained. The disk-only gate then
held the idle queue even though macOS had unused capacity within its already
allocated swap files. With runtime libraries and outputs now external, admission
was amended to require at least 512 MiB free internal disk, 2 GiB combined free
disk plus **unused** allocated swap, and at least 25% reported system memory
availability, still with one fit at a time. Occupied swap is never counted as
free. Five boundary checks exercised acceptance and each rejection boundary.
The old scheduler was stopped only after an idle/no-child guard passed; its
state was archived. The resumed scheduler reverified completed checkpoints and
started legacy temporal seed 71 at 10:24 UTC with 1,125,687,296 bytes disk free,
1,414,403,194.88 bytes unused swap and 41% reported memory availability. This
changes operational admission only. It does not change model inputs, seeds,
optimization or selection, and it cannot guarantee against later host load or
storage interruptions. See `resource_admission_amendment_20261126T1024Z.json`.

Legacy temporal seed 71 completed all 80 epochs with selected epoch 79, leaving
49/50 verified fits. To restore the disk floor for the final fit, the inactive
older `/private/tmp/ca-jepa-clean-20261125` environment was preserved intact in
`results/evolution_20261126/runtime_recovery_archives/`. All 25,151 regular files
(923,149,930 bytes), bytecode and symlink targets were verified; open-file checks
found no active use before copying or immediately before relocation. Its
original path now links to the retained copy. Observed internal space recovery
was 930,881,536 bytes. The current runtime, data and trained artifacts were not
changed. Corrected temporal seed 71 started at 11:03:35 UTC after observing
1,159,110,656 bytes of free disk, 1,779,695,616 bytes of unused allocated swap and
42% reported memory availability. The resource thresholds were unchanged.

At 11:15:53 UTC, corrected temporal seed 71 completed with 32 epochs and selected
epoch 11, resolving all 50 valid slots. Reconciliation, optimization/contract
audits, figure generation and both exported inference comparisons completed.
An external-volume I/O interruption then prevented completion of the original
ZIP write. The exact package and captured analysis source were staged internally;
all package hashes, all 1,175 run artifact hashes and the already-completed
exported inference outputs were rechecked. The recovery did not retrain a model
or claim a new inference execution. Every member of the internally built ZIP
was verified, and its replica on the project drive was subsequently SHA-256
verified. `archive_recovery_source.py`, `final_verification.json`,
`delivery_locations.json` and `export_supervisor_interruption_20261126.json`
retain this provenance. Failed exports and earlier operational states remain
historical evidence; no worker restart is required for this completed campaign.
