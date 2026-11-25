# External-data execution plan

Date: 25 November 2026.

## Primary question

Given observations through a frozen cutoff, does an image-enabled model improve
future well-level wound-area prediction over the strongest numerical-only
baseline on experiments that were not used for model or protocol development?

The existing 31-movie corpus is permanently assigned to development. It cannot
serve as confirmatory evidence because it has been repeatedly examined.

## Candidate roles

| Dataset | Proposed role | Admission state |
|---|---|---|
| GigaDB 100118 | Historical development and reproducibility | Already used; never a new external test |
| WHAD/CAMAD | External-validation candidate | Metadata only; 12.6 GB archive not yet downloaded or audited |
| HUVEC/SKOV-3 21779854 | Segmentation and representation candidate | v2 metadata verified: acquisition-unit splits; 3.7 GB CC BY 4.0 image archive; code and 66.9 MB reference standard pending local audit |
| BBBC019v2 | Segmentation/domain-shift stress test | Metadata only; heterogeneous images are not assumed longitudinal |
| Controlled 21031330 | Potential locked external test | DTA and institutional access required |

The machine currently has about 56 GiB free on the project volume. Downloading
and extracting WHAD could require more than 25 GB, so admission begins with the
archive inventory and may require additional storage before extraction.

## Admission sequence

1. Verify the repository landing page, version, license and download checksum.
2. Inventory an archive without interpreting file names as biological metadata.
3. Read dataset documentation and build an explicit experiment/well/field/time map.
4. Check exact and perceptual duplication against the existing corpus.
5. Produce the canonical manifest with immutable image hashes.
6. Run `scripts/validate_external_manifest.py`; any cross-split well, movie, path
   or content duplication rejects the manifest.
7. Freeze the accepted manifest before segmentation or forecasting work.

## Scientific gates

- Segmentation is evaluated on held-out acquisition units before it can derive a
  forecasting endpoint.
- Splits are made at the highest documented biological grouping level, never by
  frame or crop.
- A public dataset with unclear grouping may be used for representation learning
  or stress testing, but not confirmatory inference.
- The final external test remains unread until the endpoint, models, baselines,
  checkpoint rule, exclusions and analysis code are frozen.
- Public data cannot validate biomaterial ranking, tissue healing or laboratory
  decision benefit. Those require a prospective study.

## Next executable work

1. Download the smaller annotated HUVEC/SKOV-3 record after checking its actual
   archive size and available space.
2. Inventory it and construct a documentation-backed manifest.
3. Inspect WHAD remotely; download only after confirming storage headroom.
4. Build the segmentation benchmark and predeclare its acceptance thresholds.
5. Freeze the forecasting protocol, then rerun simple numerical baselines before
   any further CA-JEPA tuning.
