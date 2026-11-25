# WHAD/CAMAD pre-download audit

Date: 25 November 2026.

Status: **not admitted**.

## Verified locally

- Zenodo record: `10.5281/zenodo.12806149`, version `1.0.0-alpha`.
- Reported archive: one 12.6 GB `whad_camad.zip` file.
- Companion repository commit:
  `0807b9995f1c8c3aa920418a57616d4e1e4c9a31`.
- The companion repository describes WHAD as MCF7 and MCF10A 2D wound-healing
  images with masks; CAMAD is a different 3D adhesion/motility collection.
- Its deposited sample contains one WHAD TIFF/mask pair and six CAMAD TIFF/mask
  pairs. The WHAD sample mask is 1920 × 1440.
- The sample path exposes nested cell-line, infection/experiment and acquisition
  naming, but a path name is not accepted as proof of an independent biological
  unit or timestamp.

## Material limitations

- The repository README still contains the placeholder `datasets are available
  at XXXX` rather than a working dataset link.
- It provides no complete machine-readable table mapping images to biological
  experiments, wells, fields, treatments, frame times or independent replicates.
- The full archive combines WHAD and CAMAD; only WHAD is presently relevant to
  2D scratch forecasting.
- The GitHub code is MIT licensed. The data license must be verified from the
  Zenodo record/archive before any redistribution or derived release; a catalog
  report alone is not treated as the controlling license text.
- A 12.6 GB download plus extraction remains deferred. The 3.68 GB
  HUVEC/SKOV-3 transfer and audit are complete, but the project volume is at
  roughly 96% capacity and WHAD's grouping/license gates remain unresolved.

## Admission requirements

1. Verify the Zenodo file's exact bytes and MD5 before extraction.
2. Locate authoritative data-license text inside the archive.
3. Inventory WHAD separately from CAMAD.
4. Construct explicit experiment/well/field/time mappings from documentation;
   do not infer these solely from folder and file names.
5. Verify image/mask pairing, dimensions, duplicates, missing frames and masks.
6. Determine whether complete longitudinal sequences and future endpoints exist.
7. Group any split at the highest documented biological parent.
8. Check exact/perceptual overlap with all development datasets.

Until those checks pass, WHAD is only an external-validation candidate and
cannot be called an independent validation cohort.
