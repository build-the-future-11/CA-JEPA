# CA-JEPA confirmation megachecklist

Date frozen for the confirmation protocol: 29 November 2026. Segmentation
engineering status updated 30 November 2026 without changing the frozen
confirmation estimand.

## Verdict and scope

The development result is mixed, not yet positive confirmation. The frozen
parameter-free future-shape fallback beats the numerical comparator on reused
GigaDB and retrospective HUVEC development checks, but loses on the later
no-retuning SKOV-3 check. The next scientifically admissible improvement is a
one-shot, blinded, biological-parent-level external confirmation—not additional
retuning on any previously inspected outcome.

This checklist covers the code and protocol needed to make that future run
fail closed. It does not claim that an untouched cohort, custodian, ethics/DTA
approval, or confirmation result currently exists.

Status keys: `[x]` implemented and verified in this repository; `[ ]` requires
new external evidence or execution; `[-]` intentionally prohibited.

## A. Code and architecture

- [x] Replace the scalar-only confirmation evaluator with endpoint-aware scoring.
- [x] Support scalar MAE for compatibility fixtures.
- [x] Support 8×8 shape MAE as the primary future-shape metric.
- [x] Support thresholded 8×8 IoU as a secondary metric.
- [x] Aggregate case errors within biological parent before inference.
- [x] Compute the paired estimand as candidate minus numerical comparator.
- [x] Use a deterministic parent bootstrap with frozen seed and repetitions.
- [x] Report a one-sided paired sign-flip diagnostic without using it as the sole success gate.
- [x] Classify results as supported, negative, inconclusive, or failed-completeness.
- [x] Make any missing/failed issued prediction block the promotion claim.
- [x] Preserve every case, parent, prediction, target, error, and failure in output.
- [x] Reject duplicate case/model predictions before outcomes are opened.
- [x] Reject non-finite predictions and targets.
- [x] Reject shape vectors with the wrong length or values outside the frozen range.
- [x] Require candidate and comparator names to be distinct.
- [x] Require every manifest acquisition to map to exactly one declared case.
- [x] Require every case to map to its authoritative namespaced biological parent.
- [x] Reject training/confirmation biological-parent overlap.
- [x] Reject manifests containing outcomes in the public prefix file.
- [x] Reject unverified grouping or non-confirmation roles.
- [x] Reject physical-time incompatibility through the biological manifest validator.
- [x] Add a read-only preflight that never reads the sealed outcomes.
- [x] Bind the manifest, issued predictions, source, configuration, and model artifacts by SHA-256.
- [x] Support both fitted and parameter-free candidates.
- [x] Represent candidate and comparator fitted/parameter-free status separately.
- [x] Require a frozen model artifact when either candidate or comparator is fitted.
- [x] Require a model card/specification artifact for parameter-free candidates.
- [x] Reject unknown protocol keys to catch spelling/configuration mistakes.
- [x] Require a strict protocol schema version.
- [x] Require canonical 64-character lowercase SHA-256 digests.
- [x] Keep the frozen protocol immutable with exclusive file creation.
- [x] Verify the protocol hash before any outcome access.
- [x] Verify every bound artifact before any outcome access.
- [x] Validate the issued prediction package before any outcome access.
- [x] Claim cohort/outcome consumption before reading outcome bytes.
- [x] Keep the custody lock after partial registry-write failure for manual reconciliation.
- [x] Prevent cohort renaming from reusing the same outcome digest.
- [x] Prevent model/protocol changes from reopening a consumed cohort.
- [x] Add a CLI `preflight` command.
- [x] Add a CLI `freeze` command that emits the protocol digest.
- [x] Add a CLI `evaluate` command with explicit expected digest.
- [x] Add JSON Schemas for protocol specification, issued predictions, and sealed outcomes.
- [x] Add a machine-readable future-shape template and runbook.
- [x] Add synthetic end-to-end tests for shape evaluation and parent aggregation.
- [x] Add negative tests for malformed shapes, leakage, incomplete predictions, and artifact changes.
- [x] Add a regression test for interrupted custody claims.
- [x] Keep confirmation outcomes and custody material ignored by Git.
- [ ] Add an external append-only/WORM registry operated by the independent custodian.
- [ ] Add signed custodian attestations with independently managed keys.
- [ ] Add an external timestamp/notary for the final protocol digest.
- [-] Do not place live sealed outcomes in the source repository.
- [-] Do not make confirmation retryable after outcomes are consumed.
- [-] Do not add an override that bypasses failed biological admission.
- [-] Do not tune thresholds, masks, horizons, or exclusions on confirmation outcomes.

### A1. Automated prefix-mask bridge

- [x] Add a compact CPU-capable wound-gap segmenter.
- [x] Verify the source archive and every image against retained SHA-256 receipts.
- [x] Derive fitting and validation roles from whole acquisition groups rather than deposited frame splits.
- [x] Add paired D4 and phase-contrast augmentation for orientation/domain shift.
- [x] Add eight-view equivariant averaging and disagreement-based abstention.
- [x] Add validation-calibrated closed-gap postprocessing.
- [x] Add fail-closed mask issuance with admitted, rejected, and failed states.
- [x] Preserve the raw domain-shift failure and both correction receipts.
- [x] Execute a real SKOV-3 inference smoke after repairing the checkpoint/postprocessor interface.
- [ ] Validate the selected segmenter on independently annotated causal-prefix frames from the untouched cohort.
- [ ] Freeze an independent manual-review policy for rejected masks before confirmation outcomes are accessible.
- [-] Do not treat HUVEC/SKOV-3 segmentation performance as external forecasting confirmation.
- [-] Do not silently drop, impute, or hand-correct a rejected confirmation mask.

Measured development status: the safer v3 checkpoint reaches 0.5001 SKOV-3
acquisition-group Dice, 0.6389 closed-negative specificity, and 0.6997 coverage,
versus 0.2542 for the mean-mask control. This materially reduces the operational
mask bottleneck but does not clear the independent-validation gate. See
`docs/BOTTLENECK_CLOSEOUT_20261130.md`.

## B. Full experimental setup

### B1. Research question and estimand

- [x] Candidate: `causal_exponential_shape_fallback_v1`.
- [x] Comparator: frozen numerical-only model issued for the same cases.
- [x] Input: causal prefix masks and causal prefix numerical area values only.
- [x] Target: future 8×8 wound-gap occupancy at the frozen forecast horizon.
- [x] Primary metric: per-case mean absolute error across 64 occupancy cells.
- [x] Experimental unit: authoritative biological parent.
- [x] Parent score: mean of all eligible case-level metric values for that parent.
- [x] Primary estimand: mean paired parent difference, candidate minus comparator.
- [x] Practical margin: 0.01 shape-MAE units.
- [x] Success rule: upper two-sided 95% parent-bootstrap bound is below -0.01.
- [x] Secondary metric: thresholded IoU at the frozen 0.5 threshold.
- [x] Secondary diagnostics are non-promotional and cannot rescue a failed primary endpoint.

### B2. Cohort and independence

- [ ] Obtain an untouched external cohort from an independent data owner/custodian.
- [ ] Obtain authoritative parent IDs; filenames or acquisition folders are insufficient.
- [ ] Verify that all fields, frames, wells, wounds, and replicates from one parent stay together.
- [ ] Verify no parent, animal, acquisition, or near-duplicate image overlaps development data.
- [ ] Verify licensing, governance, DTA/ethics, and permitted computational use.
- [ ] Freeze the exact source version and content hashes.
- [ ] Enrol at least 79 parents if planning for 15% attrition.
- [ ] Retain at least 67 complete independent parents for the prespecified analysis.
- [ ] Record every screened, included, excluded, missing, and failed unit.
- [ ] Keep confirmation outcomes unavailable to the model team through prediction issuance.
- [ ] Have the custodian issue the outcome SHA-256 before protocol freeze.
- [-] Do not count frames, crops, fields, horizons, seeds, or repeated wounds as independent parents.
- [-] Do not substitute GigaDB, HUVEC, or SKOV-3 for the untouched confirmation cohort.

### B3. Frozen prediction pipeline

- [ ] Materialize the canonical biological manifest with role `confirmation` and no outcomes.
- [ ] Validate image hashes and source versions against custodian records.
- [ ] Execute the already-frozen preprocessing without recalibration.
- [ ] Generate one candidate and one comparator prediction for every case.
- [ ] Record failures explicitly instead of dropping or imputing them.
- [ ] Write the prediction package using schema version 2.
- [ ] Run `confirmation_runner.py preflight` without access to outcomes.
- [ ] Resolve every preflight error before protocol freeze.
- [ ] Freeze source, configuration, model card/checkpoint, manifest, and predictions.
- [ ] Transfer the frozen protocol SHA-256 to the independent custodian.
- [-] Do not regenerate predictions after the outcome digest is opened.

### B4. One-shot evaluation

- [ ] Confirm that the received outcome file matches the precommitted SHA-256.
- [ ] Execute the evaluator exactly once with the frozen protocol digest.
- [ ] Preserve the consumption registry even if evaluation fails.
- [ ] Preserve the failure receipt if parsing, hashing, or analysis fails.
- [ ] Report candidate and comparator parent-level MAE.
- [ ] Report paired mean difference and 95% interval.
- [ ] Report the sign-flip diagnostic as secondary evidence.
- [ ] Report every unit-level error and all missing/failed predictions.
- [ ] Report secondary IoU without changing the primary decision.
- [ ] Classify the result using the frozen rule.
- [-] Do not rerun with changed code, exclusions, seed, threshold, or endpoint.

### B5. Interpretation and release

- [ ] If supported, describe one independent confirmation of the frozen endpoint only.
- [ ] If inconclusive, retain the numerical comparator as default.
- [ ] If negative, retain and publish the negative result without retuning it away.
- [ ] Run a PROBAST+AI risk-of-bias assessment for the evaluation study.
- [ ] Complete TRIPOD+AI reporting items for the final manuscript revision.
- [ ] If animal data are used, complete ARRIVE 2.0 reporting for experimental unit, sample size,
  exclusions, randomisation, and blinding.
- [ ] Rebuild the paper only after the one-shot receipt is immutable.
- [ ] Update limitations, data availability, model card, and reproducibility instructions.
- [ ] Obtain human author review and explicit release/submission approval.
- [ ] Create a fresh tagged release and new checksum manifest.
- [ ] Submit to arXiv only from the reviewed final source package.

## C. Machine-readable schema

### C1. Public biological manifest

The existing biological manifest remains schema version 2. Every row names the
dataset, laboratory, experiment, acquisition, frame, source version, license,
physical clock, content digest, task, role, and authoritative biological parent.
For confirmation, `role` must be `confirmation`, `grouping_verified` must be
true, and `outcome` must be null. `acquisition_id` is the confirmation case ID.

### C2. Confirmation specification v2

The specification contains:

- protocol/cohort identity and paths to the public manifest and issued predictions;
- the sealed outcome digest, never the outcomes;
- candidate/comparator names and each arm's kind (`parameter_free` or `fitted`);
- exact case IDs and case-to-parent mapping;
- independent-unit requirement and development-overlap denylist;
- endpoint name, task, metric, vector length, allowed range, and IoU threshold;
- practical margin, frozen exclusions, seeds, and complete analysis rule;
- structured custodian attestation;
- explicit artifact requirements.

Normative schema: `schemas/confirmation_protocol_v2.schema.json`.

### C3. Issued predictions v2

The package contains `schema_version`, `cohort_id`, the two model names, and one
record for every case/model pair. A successful shape prediction is a 64-number
array in [0,1]. A failed prediction has `failure: true`, a nonempty
`failure_reason`, and no usable prediction. Missing records are rejected.

Normative schema: `schemas/confirmation_predictions_v2.schema.json`.

### C4. Sealed outcomes v2

The custodian package contains `schema_version`, `cohort_id`, endpoint name, and
one record per case with the authoritative namespaced biological parent and a
64-number target array in [0,1]. It must hash exactly to the digest frozen in the
protocol.

Normative schema: `schemas/confirmation_outcomes_v2.schema.json`.

## D. Acceptance gates

- [x] Unit and regression tests pass.
- [x] Repository integrity audit reports zero problems for the current development release.
- [x] Source, schema, protocol template, and documentation agree on the primary estimand.
- [x] A synthetic v2 shape study can preflight, freeze, consume, and evaluate exactly once.
- [x] Malformed or incomplete prediction packages fail before outcome consumption.
- [x] Changed frozen artifacts fail before outcome consumption.
- [x] Corrupt outcomes consume the attempt and preserve a failure receipt.
- [ ] Real cohort admission passes with at least 67 complete independent parents.
- [ ] Real custodian separation and digest issuance are documented.
- [ ] Real one-shot confirmation has been executed.
- [ ] A positive confirmation claim has been earned.

## E. Exact run order

```sh
# 1. Validate public inputs and issued predictions; does not read outcomes.
.venv/bin/python scripts/confirmation_runner.py preflight \
  --specification protocols/future_shape_confirmation_v1/specification.json \
  --artifact src/ca_jepa/confirmation.py \
  --artifact results/future_shape_fallback_candidate_v3_20261127/MODEL_CARD.json \
  --artifact results/future_shape_fallback_candidate_v3_20261127/FALLBACK_SPEC.json \
  --report results/confirmation_preflight/preflight.json

# 2. Freeze once into a new path and retain the printed SHA-256.
.venv/bin/python scripts/confirmation_runner.py freeze \
  --specification protocols/future_shape_confirmation_v1/specification.json \
  --artifact src/ca_jepa/confirmation.py \
  --artifact results/future_shape_fallback_candidate_v3_20261127/MODEL_CARD.json \
  --artifact results/future_shape_fallback_candidate_v3_20261127/FALLBACK_SPEC.json \
  --protocol protocols/future_shape_confirmation_v1/frozen_protocol.json

# 3. Only the custodian-supplied sealed outcome file enters this one-shot command.
.venv/bin/python scripts/confirmation_runner.py evaluate \
  --protocol protocols/future_shape_confirmation_v1/frozen_protocol.json \
  --protocol-sha256 THE_PRINTED_DIGEST \
  --outcomes CUSTODIAN_SEALED_OUTCOMES.json \
  --output results/future_shape_confirmation_final
```

The template intentionally cannot pass real preflight until the external cohort,
parent mapping, issued predictions, custodian attestation, and outcome digest are
supplied. That fail-closed state is the correct current result.
