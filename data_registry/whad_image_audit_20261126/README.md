# WHAD source-image audit

Status: **audit complete; forecasting admission unresolved**. No model was fitted
or scored on WHAD in this audit, and no automatic exclusions were applied.

The verified archive contains 5,490 WHAD scratch-assay TIFF images. Every image
decoded as one grayscale uint8 page. There are 111 entirely black frames and
48 nonconstant exact-pixel duplicate pairs across the MCF7 SEMA6D p4/p5 folders
(96 members, 48 redundant copies). These folder names do not establish separate
biological units. The all-black images also form one identical-pixel group.

The cross-source screen used 3,261 GigaDB frames, 1,363 HUVEC/SKOV-3 frames and
496 QPI pretraining fields. At dHash distance ≤4, one WHAD/HUVEC pair was flagged;
there were no exact raw-byte or comparison-pixel cross-source matches. Constant
images were kept as quality flags and omitted from uninformative hash matching.
The visual review showed different cellular detail in the candidate. Similar
vertical scratch geometry plausibly explains this collision; this does not
prove that every transformed duplicate is absent.

`summary.json` binds the archive audit, reference index, full quality inventory
and exact source hashes. `image_quality.jsonl` retains every image and flag.
`overlap_review.json` identifies the displayed members and records the assistant's
visual assessment, which is not an independent blinded annotation review.
`review_summary.json` summarizes the duplicate groups and binds that review.
`source_snapshot/` preserves the executed audit and fingerprint implementation.

Before forecasting admission, resolve the authoritative experiment/well/field
and acquisition-clock mapping, establish endpoint validity, specify unusable
frame handling, and put duplicate-connected acquisitions in the same split.
The 214 filename-derived sequences are not a count of independent experiments.
The separate endpoint audit contains 428 candidate annotated-frame measurements
from 19 filename-derived sequences, with geometric boundary sensitivity bands;
it does not supply the missing biological mapping.

The source images are from Leonardo O. Iheme and colleagues' **Wound Healing
Assay Dataset (WHAD) and Cell Adhesion and Motility Assay Dataset (CAMAD)**,
[Zenodo 12806149](https://doi.org/10.5281/zenodo.12806149), CC BY 4.0.
The HUVEC comparison retains its source-manifest identity and rights in
`../huvec_skov3_segmentation_manifest.csv` and `../DATASET_CATALOG.csv`.
The figure displays grayscale source images as comparison panels; full-resolution
pixel equality was checked separately from display resizing. Raw data were not
relicensed or redistributed by this audit.

The source publication supplies nominal spatial spacing (0.454 µm per axis)
and hourly recording. The endpoint audit retains a conditional area conversion
and its provenance separately; this does not establish the file-to-time mapping
or resolve the paper’s annotation-exclusion semantics.
