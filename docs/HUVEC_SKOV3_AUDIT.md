# HUVEC/SKOV-3 admission audit

Date: 25 November 2026.

The Zenodo v2 archive is admitted for **segmentation development only**. It is
not admitted as confirmatory forecasting evidence.

## Archive and segmentation manifest

- `dataset.zip`: **3,679,998,682 bytes**; published MD5
  `eae5de694812ef393128644bf9124840` matched.
- Full ZIP integrity check: passed with no compressed-data errors.
- Inventory: **2,734 files**, including **1,363 PNG images** and **1,363
  corresponding YOLO label files**; no expected image or label is missing.
- The mapping table embedded in the data archive exactly matches the one in the
  deposited code archive (SHA-256
  `57b2e544323a65c69d5b7b2e0c38967389cd30567aad6d96d8aa701e4f2c64c2`).
- Every image was streamed from the archive and hashed. The resulting
  1,363-row canonical manifest has no duplicate path, duplicate content hash,
  invalid timestamp or cross-split deposited super-key.
- Deposited segmentation partitions remain **932 train / 197 validation / 234
  test**, covering **246 split super-keys**.

The validator reports repeated timestamps within some of the 265 deposited
`group_key` values. This is expected from multiple fields/exports at a timepoint,
but it means `group_key` must not be treated as a unique forecasting movie. The
manifest's admissibility therefore does not resolve the independent longitudinal
unit.

Evidence: `data_registry/huvec_skov3_dataset_inventory.json`,
`data_registry/huvec_skov3_segmentation_manifest.csv` and
`data_registry/huvec_skov3_admission_audit.json`.

## Exact endpoint join

The join is fail-closed and uses deposited keys only:

`closure_final_long` → `whst_areas_final` → `visual_triage` → image mapping.

- **176/187** endpoint rows join to an immutable deposited image.
- **155/163** rows marked analyzable join successfully.
- **11** endpoint rows are rejected: six have no numeric final measurement in
  the measurement table, and eight have no deposited segmentation-image link
  (three rows have both defects).
- Recovered or borrowed baselines are not silently assigned to similarly named
  images.

Rejections remain in `data_registry/huvec_skov3_endpoint_join.csv`; they are not
imputed or dropped from reporting.

## Forecasting feasibility after the exact join

Only series with all required analyzable timepoints linked to images are counted:

| Task | Fully linked series | Analysis units |
|---|---:|---:|
| HUVEC 0/8/12 → 24 h | 15 | 11 |
| HUVEC 0/8 → 12 h | 25 | 17 |
| SKOV-3 0/24 → 48 h | 6 | 6 |
| SKOV-3 0/24/48 → 72 h | 0 | 0 |

These are feasibility counts, not independent-sample or power claims. The
outcomes and deposited test partition are public and have already influenced the
source study, so this cohort is development evidence.

## Executed development benchmark

Nested leave-one-analysis-unit-out evaluation finds a mixed numerical result and
a negative image-descriptor ablation. Numerical ridge improves the HUVEC
0/8/12→24 task from 3.2043 to 0.8764 area-percentage-point MAE, but is worse than
linear extrapolation on SKOV-3 (5.8020 versus 4.1893). Adding SHA-verified prefix
image descriptors worsens all three observed task scores; see
`docs/EXTERNAL_ENDPOINT_ABLATION_20261125.md`. These findings do not remove the
independence or confirmatory-cohort blockers.

## Blocking work

- Resolve what biological parent is independent across deposited
  `analysis_unit`, acquisition fields, wells and export batches.
- Assign an adequately powered, untouched forecasting cohort before freezing a
  confirmatory protocol.
- Keep the public cohort out of any claim of prospective validation, biomaterial
  ranking or laboratory decision benefit.
- Audit WHAD only when storage and grouping documentation support admission;
  its companion repository alone is insufficient.
