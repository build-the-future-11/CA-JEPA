# Raw-image automation: data and next-study design

Updated 3 December 2026. The requested priority is automated forecasting from raw
images. Reference-mask studies remain component diagnostics; they cannot qualify
the automatic pipeline. The current experiment artifacts are on the user's
PRO-BLADE hard drive. Free space increased during this work from roughly
0.6 GiB to more than 18 GiB. Storage is no longer the previously reported
immediate barrier. Full-width runtime qualification is recorded separately:
both architectures completed two synthetic gradient steps at batch 16.
SimVP first exceeded a 20% MPS allocator cap, then qualified under a 50% cap
(observed driver allocation 3.66 GB); PredFormer qualified under 20%
(1.89 GB). Neither qualification is a scientific fit or full-campaign admission.

## Executed data addition

We acquired TScratch (24), Melanoma (20), and HEK293 (12) from
[BBBC019v2](https://bbbc.broadinstitute.org/BBBC019), licensed CC BY 3.0. The
manual cell-foreground masks are inverted to wound-gap masks. Images and manual
masks are paired by exact stem and size; ZIP CRCs and content digests are checked.
The 31 alternate annotations (7 TScratch, 20 Melanoma, 4 HEK293) are retained as
measurement sensitivity, not additional samples. No exact raw-file match to the
HUVEC/SKOV-3 training manifest or decoded duplicate within these 56 images was
found. Cross-dataset near duplicates and biological parentage remain unresolved.

This is segmentation transfer only. Some filenames contain times but they do
not establish a complete, authoritative two-prefix/future forecasting join.
Do not count 56 images as 56 independent experiments or train on these outcomes
and still call them a frozen transfer test. Primary and alternate mask scores,
every rejection and all-case loss bounds must be retained.

## Priority datasets

| Data | Intended use | Admission needed |
|---|---|---|
| HUVEC/SKOV-3 v2, [Zenodo 21779854](https://zenodo.org/records/21779854) | Existing development training, measurement and end-to-end forecasting | Already exposed; source acquisition split is fixed; biological parent mapping still absent |
| BBBC019v2 three acquired subsets | New segmentation domain and annotation sensitivity | No tuning; resolve near duplicates and biological grouping before inferential claims |
| [Controlled wound series, Zenodo 21031330](https://zenodo.org/records/21031330) | Best matched candidate for a future raw-image forecast cohort | Owner/DTA access; 32 sequences at 0/24/48/72 h are reported, not 32 verified independent biological parents; obtain reviewed future masks and parent mapping |
| WHAD/CAMAD, [Zenodo 12806149](https://doi.org/10.5281/zenodo.12806149) | Larger longitudinal development after metadata repair | Resolve experiment/well/clock mapping, black frames, duplicate pairs, and annotation meaning; current filename sequences are insufficient |
| [Cell Tracking Challenge phase-contrast data](https://celltrackingchallenge.net/2d-datasets/) | Optional representation/segmentation stress | Individual cell segmentation/tracking is a different target; never silently treat cell masks as wound-gap truth |

The controlled record's displayed version is v2 while its description says
1.0.0. Preserve that discrepancy in acquisition metadata and bind actual files
if access is granted. The open HUVEC/SKOV-3 record explicitly states that v2
replaces v1, so files and reported results must not be mixed across versions.

## Rigorous automatic-pipeline study

1. Define assay, cell line, treatment, microscope, acquisition spacing, physical
   scale, intended horizon and handling of a fully closed initial wound. Record
   all exclusions before inspecting outcomes.
2. Establish laboratory/day/plate/well/field/biological-parent identifiers.
   Keep every descendant of a biological parent in one split. Plan a separate
   laboratory-held-out analysis if the intended use crosses laboratories.
3. Collect raw prefixes and blinded independent reference masks for both
   prefixes and the future. Adjudicate annotation disagreements; retain both
   original masks so measurement variation is visible. Do not use future masks
   to tune normalization, registration, segmentation, QC or forecasting.
4. On development data, compare a common numerical baseline, deterministic
   front, source-selected compact model, and full official architectures after
   resource qualification. Match prefix information and endpoint; report actual
   compute and tuning budgets instead of claiming equal capacity.
5. Freeze weights, image preprocessing, area calculation, segmentation threshold,
   QC, forecast clock, candidate, comparator and analysis before the custodian
   releases any confirmatory outcomes. Verify complete issuance first.
6. Primary endpoint: biological-parent-balanced soft occupancy MAE of the full
   automatic pipeline. Report completeness and worst-case all-case loss bounds
   alongside conditional MAE. A failed prefix is a failed forecast, not a
   discarded subject. Use a prespecified fallback only if part of the frozen
   operational system, and score the fallback on those cases.
7. Secondary diagnostics: mass error, centered spatial error, thresholded overlap,
   paired parent harm beyond a justified margin, worst 20% of paired parent
   contrasts, empty-wound specificity, prefix-area bias and annotation sensitivity.
   These are diagnostics, not a new validated composite or replacement primary.
8. Perturb illumination, resolution, crop, orientation and reported time with
   a frozen grid. Record true acquisition failures separately from synthetic
   perturbations. Stress copies are not new biological data.
9. Estimate paired parent variance and failure probability in an independent
   pilot; simulate the exact decision rule. Do not reuse the old 67/79-parent
   proposal as a validated sample size for this changed automatic pipeline.
10. Release a hash-bound source/checkpoint/prediction package and obtain
    independent-host replay and methodological review. Author approval and
    submission are separate from writing a complete manuscript.

The 12-fit current campaign has fixed HUVEC source splits, three initialization
seeds, four factor arms, 12 epochs per arm, 128-pixel inputs and 29,777 parameters.
The two factors are robust photometry/resolution augmentation and soft area-loss
weight one. Acquisition-balanced training, acquisition-balanced validation and
the source-only threshold objective are common to every arm. The full-factor arm
is declared primary, seed 11 is the primary reproducible realization, and all
three seeds are reported. Seeds do not increase the biological sample size.

No new cohort admission, protected confirmation, public submission, external
message or publication is implied by this plan or the development results.
