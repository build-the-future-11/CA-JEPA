#!/usr/bin/env python3
"""Derive nominal physical areas without promoting candidate endpoints to admission."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    root = Path('data_registry/whad_endpoint_audit_20261126')
    source_path = root / 'published_calibration.json'
    source = json.loads(source_path.read_text())
    spacing = source['nominal_pixel_size_um']
    if spacing != [0.454, 0.454] or source['dataset'] != 'WHAD':
        raise ValueError('Unexpected published calibration contract')
    input_path = root / 'endpoints.json'
    rows = json.loads(input_path.read_text())
    output = root / 'nominal_calibrated_areas.json'
    if output.exists():
        raise FileExistsError('Retained calibration derivation is immutable')
    derived = [{'image_member': row['image_member'], 'gap_mask_sha256': row['gap_mask_sha256'],
                'gap_area_pixels': row['measurements']['gap_area_pixels'],
                'nominal_area_um2': row['measurements']['gap_area_pixels'] * spacing[0] * spacing[1],
                'nominal_area_mm2': row['measurements']['gap_area_pixels'] * spacing[0] * spacing[1] / 1e6,
                'calibration_scope': 'Published dataset-wide nominal spacing; per-acquisition applicability unresolved',
                'admission': 'NOT_ADMITTED'} for row in rows]
    output.write_text(json.dumps(derived, indent=2, allow_nan=False) + '\n')
    receipt = {'status': 'nominal_source_calibration_applied_to_candidate_areas',
               'utc': datetime.now(timezone.utc).isoformat(), 'frames': len(derived),
               'endpoints_sha256': sha(input_path), 'source_calibration_sha256': sha(source_path),
               'output_sha256': sha(output), 'script_sha256': sha(Path(__file__)),
               'claim_boundary': 'A unit conversion under published nominal spacing, not validated wound area, verified per-file calibration, a time mapping or a forecasting experiment.'}
    (root / 'nominal_calibration_receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
