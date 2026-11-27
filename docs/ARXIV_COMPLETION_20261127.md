# arXiv completion ledger - 27 November 2026

## Deliverables

- Final paper: `output/pdf/CA_JEPA_Image_Shape_Audit_arXiv_20261127.pdf`
- TeX source archive: `output/arxiv/CA_JEPA_Image_Shape_Audit_arXiv_20261127_source.tar.gz`
- Submission metadata: `output/arxiv/CA_JEPA_Image_Shape_Audit_arXiv_20261127_SUBMISSION_NOTES.md`
- Hash receipt: `output/arxiv/CA_JEPA_Image_Shape_Audit_arXiv_20261127_receipt.json`

The paper is 13 pages with eight tables and one figure. It reports normalized
future-area results, the coarse future-shape endpoint, all retained control
studies, the failed learned HUVEC transfer, the favorable post-failure HUVEC
fallback, and the negative no-retuning SKOV-3 check.

## Final research push

The already frozen exponential fallback was applied once to six eligible SKOV-3
series at 0/24-to-48 hours. It did not improve the primary metric: shape MAE is
0.082480 versus 0.068849 numerical, a +0.013631 difference. Three units improve
and three are harmed. This result is negative and no subsequent rule or
hyperparameter was selected.

## Technical preflight

- Standalone source archive recompiles in an isolated directory.
- `main.tex` is at archive root and all paths are relative.
- All ten source/figure dependencies plus `MANIFEST.json` are present and
  content-hash verified.
- No TeX warnings, overfull boxes or unresolved references remain.
- PDF has 13 letter-size pages, embedded outline fonts, no Type-3 fonts, no
  encryption, no form fields and no JavaScript.
- All rendered pages were visually reviewed for clipping, overlap, table width,
  figure legibility, page numbering and section transitions.
- The figure is supplied as PNG to avoid Type-3 fonts in the generated PDF.
- The expanded repository integrity audit passes with zero problems after
  binding the SKOV-3 result, repaired GigaDB receipt, v3 mixed-transfer candidate,
  final PDF and TeX source archive.

The source archive follows arXiv's TeX-source expectations: it contains the TeX
source rather than relying on a generated PDF, includes every referenced local
asset, and avoids absolute paths and last-minute untested changes.

## Remaining human submission choices

No upload or submission occurred. The author still needs to confirm the exact
title/abstract, choose the arXiv license, choose the final category and any
cross-list, confirm author declarations, and perform the account/endorsement and
submission steps. Suggested metadata are `cs.CV` primary, `cs.LG` cross-list,
and optional author review of `q-bio.QM`.
