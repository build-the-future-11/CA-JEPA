# Current development model cards

Version: 1 December 2026. These cards describe the executed versions, not a
future confirmation selection. No model is authorized as a clinical tool,
biomaterial-ranking tool, autonomous laboratory controller or validated service.

## Fixed boundary/numerical hybrid

**Intended use:** nonclinical, exploratory 8x8 wound-gap occupancy forecasting on
the three exposed development domains. **Inputs:** two finite binary 256x256
causal prefix masks, area percentages, strictly ordered times, forecast time,
and a numerical prediction made with its retained feature contract. Images or
masks from the future must never enter issuance. Reference-area results assume
human-provided information; automatic-area results are reported separately.

**Algorithm:** causal linear erosion retaining deepest wound pixels, fractional
ties preserving mass, coarse aggregation, then an equal 50/50 blend with the
fitted numerical model. The numerical checkpoint and target anchor are required;
the whole hybrid is not parameter-free. The weight was declared after a failed
standalone SKOV-3 boundary test; all these outcomes are exposed development.

**Evidence:** SKOV-3 MAE 0.063733 versus retrospective strongest non-hybrid
0.067044, but only 2/6 units improve, the interval includes no benefit, and the
0.01 margin is not met. It loses to the strongest tested method in GigaDB and
HUVEC. No universal superiority, clinical utility or independent confirmation.

**Failures/exclusions:** fewer than two prefixes, invalid/binary-mask violations,
nonfinite or out-of-range areas, nonincreasing times and invalid horizons reject.
Every admitted case must have an explicit forecast or failure. Reference-mask
results exclude any assertion of automatic segmentation validity. Keep historical
failures and do not retune on protected outcomes.

## Historical fitted numerical comparator

**Role:** retained conservative default, not a claim of optimality. It predicts
the same occupancy endpoint using scalar prefix features, a fitted residual
kernel and the retained shape anchor. Training uses historical GigaDB development
groups; the new GigaDB cache averages repeated held-out predictions. HUVEC/SKOV-3
use the existing transfer feature mapping. Different prefix contracts prevent a
claim of equal information across all newly fitted baselines.

**Performance:** SKOV-3 reference-area MAE 0.068849; with v4 automatic areas,
0.090182. Area measurement error affects it materially. It does not output a
validated predictive interval. Check the saved feature/checkpoint/anchor hashes;
do not reuse a checkpoint with a new feature mapping without a new study.

## Strong deterministic comparators

Linear erosion was selected on the two source domains before the new SKOV-3
ranking. Constant front speed is the observed HUVEC winner; damped last-shape is
the observed SKOV-3 non-hybrid winner. They use causal geometry/scalars, have no
learned weights and were compared on the same 68 cases. Their domain-specific
rankings are retrospective, and none is a globally established strongest model.
The new study must select its comparator before its own outcomes are accessible.

## v4 segmentation and automatic hybrid

**Provenance:** 29,777-parameter compact U-Net, 16-epoch HUVEC development run at
128 pixels, epoch 14 selected by HUVEC validation, threshold 0.7, minimum gap 0.05.
D4 averaging, uncertainty/disagreement QC and rejection remain mandatory. A
prefix frame rejected by QC prevents a complete automatic forecast. Zero initial
estimated area is an explicit failure. No target label selected this checkpoint.

**Evidence:** exposed SKOV-3 segmentation Dice 0.628324, closed-negative
specificity 0.972222, image QC coverage 0.939940. All six original forecast cases
complete; fully automatic hybrid MAE is 0.089638. These are separate populations
and metrics; segmentation Dice does not establish forecasting improvement.

**Stress findings:** the new seven-variant test shows substantial loss of
completeness under illumination/resolution/crop changes. Automatic prefix-area
error and failure rates remain unresolved. Independent prefix review and a
deployment-specific input contract are required before any new-cohort claim.

## Version bindings

- `src/ca_jepa/boundary_forecast.py`: `36f2aac06d0517f64fc632c47259b61eaa61439eb8bed76442cfd67b9debe996`
- `src/ca_jepa/shape_baselines.py`: `9909d9cce52607d715624891cffa52403b3c7340d5f77c12deeff98602c1ecd7`
- `src/ca_jepa/segmentation.py`: `00eda99d913187300407a74534133301ee328db31948aeddcf68923ca6e3b76f`
- `results/future_shape_candidate_20261127/numerical_model.npz`: `c4e2caf8e5419e51062acb9207e8137d798972871fa2f9fdb279177aba4658c5`
- `results/future_shape_candidate_20261127/target_shape_anchor.npy`: `33812d1244d5cd221c28f050e8a15ce76dae13bfbe02a8dd03ed53c3c1eafc04`
- `results/scratch_segmenter_v4_resolution_20261201/checkpoint.pt`: `165b8f31ddbc093e6d89fc35dc2d618aaa3dcfd79419f2eb4ec5059055ddee05`

Evidence: `results/completion_diagnostics_20261201/receipt.json`,
`results/research_closeout_20261201/challenge_audit.json`, and each original study receipt.
