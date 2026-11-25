# Descriptor-shuffle ablation invalidation

Status: **resolved by separate corrected runs; all ten original descriptor-shuffle results remain invalidated for descriptor inference**.

This notice concerns the `shuffled_descriptor` arms of `results/engineering_v1` and `results/public_v1`. It does not invalidate the primary CA-JEPA versus fixed-weight JEPA comparison. The original artifacts remain retained as execution records; they must not be counted as valid evidence isolating descriptor association. The historical audit and repair plan below preserve chronology; the resolution records the final state.

## Code evidence

Both frozen source snapshots contain the same ordering in `ca_jepa/training.py`:

| Line | Operation | Consequence |
| --- | --- | --- |
| 48 | `torch.manual_seed(seed)` inside `seed_all` | Initializes the global PyTorch RNG. |
| 196 | `seed_all(seed)` in `train_run` | Establishes the nominal seed before preprocessing and model construction. |
| 205–206 | `if spec.get("metadata")=="shuffle": ... torch.randperm(len(full["metadata"]))` | Draws from the global RNG only in the shuffled-descriptor arm. No private generator is supplied. |
| 217 | `model=CAJEPA(cfg)` | Initializes model parameters after the arm-specific RNG consumption. |

The immutable references are:

- `results/engineering_v1/source_snapshot/ca_jepa/training.py`, SHA-256 `85e426c1a073d11ce056c418aaf267306687acaf392869f76ef8420931822af6`.
- `results/public_v1/source_snapshot/ca_jepa/training.py`, SHA-256 `292231958e0bea2c9d84a566f2629916baf6b8acc13db7676a9117bb00733875`.

At this audit, the working `src/ca_jepa/training.py` has the latter hash and the same line numbers. These references remain the evidence even when the working source is later repaired.

The defect is not that metadata are intentionally permuted. It is that this intervention also changes initialization and potentially subsequent global-RNG draws. A nominally matched seed therefore does not compare descriptor association while holding the model's random initialization fixed.

## Independent minimal check

An audit-only compact-model fixture used seed 11, four numerical features, two metadata features, one context feature, and 48 permuted rows. Constructing `CAJEPA(ModelConfig.compact(...))` directly after `torch.manual_seed(11)` was compared with constructing it after the same seed followed by `torch.randperm(48)`. **56 state tensors differed**, beginning with `encoder.body.0.body.0.weight`. This was an initialization check, not a training or efficacy experiment.

A separate check supplied `generator=torch.Generator().manual_seed(11)` to `torch.randperm(48)`. The global RNG state remained exactly unchanged. This supports the proposed repair but does not substitute for an integration regression test of the repaired training path.

## Scope and interpretation

The five original engineering receipts for seeds 11, 23, 37, 51, and 71 remain completed computational runs. They are **not five valid descriptor-ablation results**. At the time this notice was written, no public shuffled-descriptor receipt had yet completed; every original public run using the frozen affected path is subject to the same invalidation, regardless of whether it subsequently completes.

The primary CA-JEPA and fixed-weight JEPA arms do not enter this shuffle branch. Other arms do not acquire this particular initialization confound through the branch. This scope statement is limited to the identified defect; it does not imply that every other scientific claim has been validated.

The primary numerical conclusions and their retained group-bootstrap contrast are unaffected by this defect. No favorable or unfavorable original shuffled-descriptor score should be used to argue that metadata help, hurt, or are unnecessary. The original scores can be shown for audit only, explicitly labeled invalid for this contrast. Aggregate execution counts may include them as completed jobs, but counts of valid ablation evidence must exclude them.

## Repair and replacement plan

The source is currently frozen for active public and shift runners. This audit makes no source change. After those runners and planned adaptation evaluations finish, the owner will:

1. Create a dedicated, explicitly seeded permutation generator so descriptor shuffling does not alter the global RNG stream.
2. Verify that the original and shuffled arms have identical pre-training model states at the same initialization seed, while the intended metadata assignment changes. The test should also verify that the shuffle leaves global RNG state unchanged.
3. Retain the original source snapshots, configurations, predictions, receipts, and invalidation notice. Do not overwrite or relabel the original runs as corrected.
4. Run the five declared seeds for each dataset in separate `corrected_v2` output directories, keeping data, partitions, training budget, checkpoint-selection rule, and other hyperparameters fixed. Record the repair's source hash and permutation seed or assignment.
5. Regenerate tables and plots so corrected results have explicit provenance and original results remain labeled invalid. Report any corrected failures and missing seeds rather than treating a partially completed replacement as five completed runs.

No corrected metrics exist in this notice. A completed repair or rerun will require new receipts and an appended resolution statement.

## Manuscript consequences

The main text and figure captions identify the original descriptor-shuffle arm as invalidated and the replacement as pending. The generated result section and report tables must carry the same distinction when regenerated. A statement that the full ablation record is retained is a provenance statement, not a claim that every retained arm is scientifically admissible. The public abstract should be updated only from completed public reports; the pending correction must not be silently treated as valid descriptor evidence.

## Resolution: 18 November 2026

Both corrected suites completed all five declared seeds with no failures: `results/engineering_descriptor_corrected_v2` and `results/public_descriptor_corrected_v2`. The source digest is `68d80eed4faa458a9f7a19fcb51db7821d9773ef331cb7b5369afc8c1d8d1f07`. The same dataset content hashes, role partitions, hyperparameters, and seeds are retained; a dedicated regression test checks all five seeds for unchanged global RNG and identical pre-training model state. The repaired package passed 80 tests.

Two additional defensive changes in the replacement source skip unused extreme components in NumPy moments for a pure-zero hurdle distribution and reject nonfinite online gradients before an optimizer step. Neither changes the successful training arithmetic of the primary comparisons; their earlier source snapshots remain retained.

Original and replacement artifacts remain separate. `results/invalidated_runs.json` lists the ten inadmissible original descriptor receipts. `results/final_comparison/engineering.json` and `public.json` replace only the descriptor arm and retain the original result in an explicitly invalidated field. This correction occurred after screening and is not a pristine confirmatory study.
