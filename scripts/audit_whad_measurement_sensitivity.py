#!/usr/bin/env python3
"""Quantify geometric mask sensitivity; these bands are not confidence intervals."""
import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import zipfile

import numpy as np
from PIL import Image
from scipy import ndimage

from ca_jepa.endpoints import whad_gap_mask


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--endpoint-audit', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError('Use a new immutable sensitivity output')
    source = args.endpoint_audit / 'endpoints.json'
    endpoints = json.loads(source.read_text())
    provenance = json.loads((args.endpoint_audit / 'summary.json').read_text())
    module = Path('src/ca_jepa/endpoints.py')
    if hashlib.sha256(module.read_bytes()).hexdigest() != provenance['endpoint_module_sha256']:
        raise ValueError('Run with the exact endpoint module retained in the audit source snapshot')
    radii = [1, 3, 5]
    records = []
    with zipfile.ZipFile(args.archive) as archive:
        for index, endpoint in enumerate(endpoints):
            main, detached = None, []
            for item in endpoint['masks']:
                payload = archive.read(item['member'])
                if hashlib.sha256(payload).hexdigest() != item['sha256']:
                    raise ValueError('Mask content changed')
                with Image.open(io.BytesIO(payload)) as image:
                    pixels = np.asarray(image).copy()
                if item['type'] == 'main_cells':
                    if main is not None:
                        raise ValueError('Multiple main-cell masks')
                    main = pixels
                else:
                    detached.append(pixels)
            gap = whad_gap_mask(main, detached)
            if hashlib.sha256(gap.tobytes()).hexdigest() != endpoint['gap_mask_sha256']:
                raise ValueError('Gap reconstruction changed')
            point = float(gap.mean())
            if point != endpoint['measurements']['gap_area_fraction']:
                raise ValueError('Endpoint point estimate changed')
            bands = []
            if gap.any() and not gap.all():
                pad = max(radii) + 1
                inside = ndimage.distance_transform_edt(np.pad(gap, pad, constant_values=True))[pad:-pad, pad:-pad]
                outside = ndimage.distance_transform_edt(np.pad(~gap, pad, constant_values=True))[pad:-pad, pad:-pad]
                for radius in radii:
                    lower = float(np.mean(gap & (inside > radius)))
                    upper = float(np.mean(gap | (outside <= radius)))
                    if not 0 <= lower <= point <= upper <= 1:
                        raise AssertionError('Geometric containment failed')
                    bands.append({'radius_pixels': radius, 'lower': lower, 'upper': upper, 'width': upper - lower})
            else:
                bands = [{'radius_pixels': radius, 'lower': point, 'upper': point, 'width': 0.0} for radius in radii]
            if any(a['lower'] < b['lower'] or a['upper'] > b['upper'] for a, b in zip(bands, bands[1:])):
                raise AssertionError('Sensitivity is not monotonic in boundary radius')
            records.append({'image_member': endpoint['image_member'], 'point_gap_fraction': point, 'bands': bands})
            if (index + 1) % 50 == 0:
                print(f'Checked boundary sensitivity for {index + 1}/{len(endpoints)} frames', flush=True)
    result = {'status': 'geometric_sensitivity_only', 'utc': datetime.now(timezone.utc).isoformat(),
              'archive_sha256': provenance['archive_sha256'],
              'endpoint_inventory_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
              'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'endpoint_module_sha256': provenance['endpoint_module_sha256'],
              'frames': len(records), 'radii_pixels': radii,
              'assumption': 'Perturb only existing in-frame cell/gap boundaries by the stated Euclidean pixel radius; clip to the field of view. Do not invent distant missed regions or move the field-of-view border.',
              'radius_origin': 'Explicit diagnostic radii, not estimated annotation error or physical distances',
              'width_summary': {str(radius): {'median': float(np.median([r['bands'][i]['width'] for r in records])),
                                              'maximum': float(max(r['bands'][i]['width'] for r in records))}
                                for i, radius in enumerate(radii)},
              'claim_boundary': 'These geometric bands are not calibrated uncertainty or confidence intervals. They do not measure annotator bias, missing detached-cell annotations, biological independence or forecasting efficacy.',
              'records': records}
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'records'}, indent=2))


if __name__ == '__main__':
    main()
