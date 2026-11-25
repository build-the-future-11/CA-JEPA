# HUVEC/SKOV-3 metadata audit

This audit reads the deposited v2 mapping and supervised endpoint tables. It does not admit the dataset for forecasting.

- Active segmentation images: **1363** across **246** deposited acquisition units.
- Deposited partition counts: `{'test': 234, 'train': 932, 'val': 197}`.
- Acquisition units crossing deposited partitions: **0**.
- Supervised endpoint rows: **187**; analyzable rows: **163**.
- Analyzable longitudinal series: **52** across **35** analysis units.

## Candidate forecasting tasks

These counts are eligibility diagnostics, not a frozen split or a claim of independence.

| Task | Series | Analysis units |
|---|---:|---:|
| huvec_prefix_0_8_12_target_24 | 17 | 11 |
| huvec_prefix_0_8_target_12 | 29 | 19 |
| skov3_prefix_0_24_target_48 | 8 | 8 |
| skov3_prefix_0_24_48_target_72 | 0 | 0 |

## Blocking work

- Verify the 3.7 GB image archive and join every endpoint row to immutable image content.
- Determine whether `analysis_unit` represents a well, acquisition field, or a lower-level technical replicate from source documentation.
- Freeze a forecasting-specific group split; the deposited segmentation split must not be assumed valid for forecasting.
- Check overlap with GigaDB/BBBC images and ensure no final-test unit enters segmentation or representation training.
