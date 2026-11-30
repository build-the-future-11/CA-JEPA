# Resumable handoff

## Confirmation protocol v2 implemented, 30 November 2026

The external-confirmation software and experiment schema are now implemented;
the real confirmation experiment remains blocked on external evidence. Read
`docs/CONFIRMATION_MEGACHECKLIST_20261129.md` and
`protocols/future_shape_confirmation_v1/README.md` before any confirmation work.

The v2 path adds strict public-manifest, issued-prediction and sealed-outcome
schemas; true shape-MAE and secondary IoU scoring; biological-parent aggregation;
frozen parent bootstrap/sign-flip analysis; separate fitted/parameter-free arm
types; mandatory fitted-model artifact binding; preflight without outcome access;
and fail-closed custody after interrupted registry writes. The template rejects
its placeholder outcome digest and cannot be mistaken for a real protocol.

Verification on the final source passes 203 tests and scoped lint. The expanded
repository audit passes with zero problems, 485 verified training receipts, 459
usable non-smoke runs, no missing declared runs and all declared jobs resolved.
Historical failed runs remain retained, so all-declared-successful is correctly
false.

Do not execute a real freeze or evaluation until an independent custodian
provides an untouched admitted cohort, authoritative case-to-parent mapping,
at least 67 complete independent parents (79 recruited at 15% attrition), a
sealed outcome digest, and the frozen numerical comparator artifact. No real
confirmation outcomes were accessed or evaluated in this implementation wave.

## arXiv-ready mixed-result paper, 27 November 2026

The final bounded push is complete. The frozen fallback was applied once,
without retuning, to six eligible SKOV-3 acquisition units. It loses on the
primary shape-MAE metric: 0.082480 versus 0.068849 numerical; three units improve
and three are harmed. The paired difference is +0.013631 with descriptive
interval [-0.011151, 0.041697]. This negative transfer is retained under
`results/skov3_future_shape_transfer_20261127`. The updated candidate package
`results/future_shape_fallback_candidate_v3_20261127` binds the favorable
GigaDB/HUVEC results and the negative SKOV-3 check. Numerical inference is the
conservative transfer default; the fallback remains a frozen experimental
shape candidate.

The rewritten 13-page paper is
`output/pdf/CA_JEPA_Image_Shape_Audit_arXiv_20261127.pdf`. Its standalone TeX
source is
`output/arxiv/CA_JEPA_Image_Shape_Audit_arXiv_20261127_source.tar.gz`, with
metadata notes and a hash receipt beside it. The archive recompiles in an
isolated temporary directory with no warnings, relative paths only, 11 verified
members, embedded outline fonts, no Type-3 fonts and no JavaScript. All rendered
pages were visually inspected. The paper reports the area-model negatives,
positive GigaDB shape result, failed learned HUVEC transfer, favorable
post-failure HUVEC fallback, and failed no-retuning SKOV-3 transfer. No arXiv
upload, endorsement, moderation or submission occurred.

Final verification passes: 195 tests, scoped lint, isolated source-archive
recompilation, PDF visual/font/JavaScript checks, artifact receipt hashes, and
the expanded repository integrity audit with zero problems. The audit binds the
SKOV-3 result, corrected GigaDB receipt chain, v3 mixed-transfer candidate, final
PDF and arXiv source archive.

## Frozen causal future-shape fallback, 27 November 2026

The frozen experimental development candidate is
`causal_exponential_shape_fallback_v1`, packaged and hash-bound under
`results/future_shape_fallback_candidate_v3_20261127`. It keeps the last causal
coarse wound support and projects its occupancy using the nonincreasing ratio
from the last two area observations; it has no fitted parameters.

The fallback is positive in two development domains but negative in the final
SKOV-3 transfer check. On retained
GigaDB outer-fold forecasts it reaches shape MAE 0.052551 versus 0.115506 for
the numerical model and 0.087489 for the learned-anatomy model, improving 24/28
acquisition movies. On the retrospective HUVEC transfer check it reaches
0.050643 versus 0.075718 numerical, a difference of -0.025075 with descriptive
11-unit bootstrap interval [-0.052281, -0.001721]; 7/11 acquisition units
improve. The predeclared 0.01 practical margin is cleared. These are positive
development results, not independent confirmation: HUVEC was previously
examined for scalar-area development, only 11 acquisition units are available,
and biological-parent identity and blinded outcome custody are absent.

The original frozen learned-image transfer is a retained negative result:
HUVEC shape MAE 0.094036 versus 0.075718 numerical, worse in 7/11 units. Do not
rewrite it as a success. The learned anatomy branch and exponential fallback
remain experimental; the numerical comparator is the conservative transfer
default. The secondary
late-linear rule scored 0.045251 on HUVEC but was not promoted because it was not
the predeclared primary fallback. Full records are under
`results/external_future_shape_20261127`,
`results/external_shape_fallbacks_20261127`, and
`results/future_shape_fallback_gigadb_20261127`.

Final verification passes: 195 tests, lint for all new/changed fallback code,
and the repository integrity audit with zero problems, 485 verified training
receipts, 459 usable non-smoke runs, zero missing declared runs and all declared
jobs resolved. Historical limitations and retained failures remain explicit;
`all_declared_jobs_successful` is therefore correctly false.

## Positive future-shape development result, 27 November 2026

A separately declared, more image-sensitive endpoint now has positive development
evidence. Prefix-only published wound anatomy predicts future 8x8 gap shape with
movie-held-out MAE 0.087489 versus 0.115506 for a matched numerical model; IoU is
0.410919 versus 0.286676. Twenty-four of 28 outcome-bearing movies improve. The
descriptive movie-bootstrap interval for image-minus-numerical MAE is
[-0.038811, -0.017694], and the acquisition-level paired sign-flip diagnostic is
0.00003. All 235 forecasts reproduce exactly. Real anatomy also beats static,
training-mean and shuffled controls; see
`results/future_shape_controls_20261127/summary.json` and `contrasts.json`.

This does not reverse the negative/mixed scalar-area result. It is a different
future spatial-shape endpoint, still development-only because biological parents
are unresolved. The learned all-development candidate and numerical comparator
are hash-bound under `results/future_shape_candidate_20261127`; reload error is
zero. Their external transfer was subsequently negative, so use the causal
fallback above as the current development candidate.
The external confirmation template fixes a 0.01 practical margin and plans for
67 complete or 79 recruited independent parents using the development SD only
as a proxy. Do not freeze or run confirmation until an external custodian supplies
the admitted manifest, case-parent map and sealed outcome digest. No data-owner
reply was present at the 27 November Gmail check.

The attempted selective gates do not support scalar-area promotion. The original
image-feature gate improves MAE by 0.000095 with randomized-label p=0.54; the
anatomy gate improves by 0.001248 but shuffled anatomy does better and the
randomized-label p=0.47. The numerical area model remains the default.

## Current preprint review package, 26 November 2026

Read `docs/PREPRINT_COMPLETION_20261126.md` and the new 11-page paper at
`output/pdf/CA_JEPA_Incremental_Image_Audit_20261126.pdf`.
All 60 corrected neural fits and 8,132 kernel solves were reproduced in a fresh
hash-locked package environment on the same host: all 3,460 forecast rows match
exactly. Rebuilt kernel/motion/pixel arrays also match exactly. All 118 selected
checkpoints (60 neural, 58 kernels including the new series sensitivity) replay.
190 tests pass. The complete local review bundle repairs the earlier missing
feature/teacher/QPI dependencies; see its delivery receipt, not old archive names.
The new 486-solve filename-series sensitivity favors the image-capable kernel,
but training-mean image replacement does better. No image default promotion.
Ryan Gomez confirmed sole authorship and omission of affiliation; the PDF already matches.
Human author declarations, review, release authorization and external
dataset access remain unresolved; no submission occurred. No training worker
needs to be resumed. Historical studies remain immutable.

## Completed image-improvement follow-up, 26 November 2026

Three new families were evaluated: spatial kernel, motion-feature neural heads,
and a task-trained pixel CNN. All 60 corrected neural fits are complete, with
60 original attempts preserved after repairing the closed-anchor gradient issue.
The image candidate improves historical MAE by only 0.37% and does not generalize
in grouped evaluation. Numerical default retained; no worker restart required.
See `results/image_improvement_20261126/REPORT.md`, `summary.json`,
`gradient_amendment.json` and `verification.json`. All corrected checkpoints
were reloaded and reproduced; 190 tests pass. Further tuning on reused outcomes
is exploratory and cannot establish independent image benefit.

## Completed development execution, 26 November 2026

All 50 valid runs and the verified export are complete. Read
`docs/EVOLUTION_EXECUTION_20261126.md`, `results/evolution_20261126/RESULTS.md`
and `final_verification.json`; do not restart historical queues/finalizers.
183 tests passed, 25 corrected checkpoint audits passed, and both exported
inference checks passed. The numerical comparator remains the default because
the small image difference is inconclusive and its exact mixture is worse.
Invalidated anchor attempts remain excluded; corrected source is
`repaired_source_v2`. No independent biological confirmation was executed.

The verified archive is
`results/evolution_20261126/CA_JEPA_Development_Model_20261126_RECOVERED.zip`.
Its persistent internal replica and backup scope are recorded in
`results/evolution_20261126/delivery_locations.json`. External I/O interrupted
the original ZIP write; the recovery reverified the immutable package and all
run artifacts without changing training. The package holds ten selected
checkpoints; the other forty and raw datasets remain on the external drive.

The controlled-data eligibility inquiry, WHAD metadata inquiry and porcine
access/endpoint inquiry were sent with explicit user authorization. Their
`data_registry/*_inquiry_sent_20261126.json` receipts are authoritative send
records. Access/DTA and authoritative biological mapping remain unresolved.
Ryan's name and Gmail were used without claiming institutional affiliation.
WHAD's full archive and all 5,490 scratch images were audited; 428 candidate
endpoints do not establish admitted labels, biological parents or physical clocks.

## Historical terminal state before the new campaign

Engineering and public-development execution are complete for the admitted
scope. Evidence is mixed/negative: numerical models remain strongest, and the
new external image-descriptor ablation is negative. Starting more image-model
search on the same public outcomes would be post-hoc optimization, not stronger
confirmation.

## Required next actions (updated for current access status)

1. Obtain authoritative biological-parent metadata for any proposed external
   cohort. If it cannot be obtained, exclude that cohort from inferential claims.
2. Await the controlled-data owner response to the sent eligibility inquiry.
   Resolve actual eligibility, governance and the DTA before obtaining restricted
   data; no institutional affiliation or approval is established by the inquiry.
3. Fix the practical improvement margin and independent-unit pilot SD, then run
   `scripts/plan_paired_sample_size.py`.
4. Assign an untouched cohort with enough independent units and keep its outcomes
   unread while freezing code, preprocessing, model arms, tuning, exclusions,
   analysis and stopping rules.
5. Run the frozen confirmation once. Preserve negative/inconclusive outcomes.
6. Only then revise the paper's scientific claims, verify a current venue/track,
   collect real author facts, rebuild the PDF and create a new audited release.

## Historical operational facts (v4, before this campaign)

- The final local integrity audit passes with 8,889 bound artifacts and 422
  verified training receipts; all declared jobs are resolved and failed trials
  remain retained.
- The 38-page v4 paper and the 9,854-file v4 repository archive were built and
  verified locally. Their exact hashes are recorded in
  `data_registry/manuscript_build_v4.json` and `output/package_receipt_v4.json`.
- No Git remote is configured; nothing was pushed.
- Nothing was uploaded or sent to “Percy”; no authorized destination was supplied.
- No paper was submitted or released publicly.
- WHAD's 12.6 GB archive remains deferred because authoritative grouping metadata
  is missing and the project volume is at roughly 95% capacity.
- External-volume I/O interruptions are retained in
  `data_registry/huvec_skov3_download_failures.json`.
