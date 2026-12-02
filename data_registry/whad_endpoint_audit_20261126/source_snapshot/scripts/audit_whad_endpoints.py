#!/usr/bin/env python3
"""Measure verified WHAD cell-mask complements; keep biological admission closed."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
import tifffile

from ca_jepa.endpoints import scratch_morphology, whad_gap_mask


PAPER = 'https://doi.org/10.1109/IEEEDATA.2024.3481394'
AUTHOR_COPY = ('https://www.researchgate.net/publication/384998531_Collection_Wound_Healing_'
               'Assay_Dataset_WHAD_and_Cell_Adhesion_and_Motility_Assay_Dataset_CAMAD')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--structural-audit', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError('Use a new immutable endpoint-audit directory')
    summary = json.loads((args.structural_audit / 'summary.json').read_text())
    inventory_path = args.structural_audit / 'mask_inventory.json'
    masks = json.loads(inventory_path.read_text())
    if summary['binary_mask_count'] != len(masks) or summary['joined_masks'] != len(masks):
        raise ValueError('Every mask must be binary and joined before endpoint construction')
    grouped = defaultdict(list)
    for row in masks:
        grouped[row['image_candidate']].append(row)
    names = sorted(grouped)
    selected = set(np.linspace(0, len(names) - 1, 12, dtype=int).tolist())
    panels, records = [], []
    with zipfile.ZipFile(args.archive) as archive:
        for index, name in enumerate(names):
            rows = grouped[name]
            main = [row for row in rows if row['annotation_suffix'] is None]
            if len(main) != 1:
                raise ValueError(f'Exactly one main-cell mask required: {name}')
            arrays = {}
            for row in rows:
                payload = archive.read(row['mask'])
                if hashlib.sha256(payload).hexdigest() != row['mask_sha256']:
                    raise ValueError('Mask content differs from the structural audit')
                with Image.open(io.BytesIO(payload)) as image:
                    arrays[row['mask']] = np.asarray(image).copy()
            gap = whad_gap_mask(arrays[main[0]['mask']],
                                [arrays[r['mask']] for r in rows if r['annotation_suffix'] is not None])
            payload = archive.read(name)
            with tifffile.TiffFile(io.BytesIO(payload)) as image:
                pixels = image.pages[0].asarray()
            if pixels.shape != gap.shape:
                raise ValueError('Raw image dimensions differ from annotations')
            match = re.search(r'_t(\d+)(?=_|\.)', name)
            sequence = name[:match.start(1)] + '*' + name[match.end(1):] if match else name
            record = {'image_member': name, 'image_sha256': hashlib.sha256(payload).hexdigest(),
                      'filename_sequence': sequence, 'filename_index': int(match[1]) if match else None,
                      'gap_mask_sha256': hashlib.sha256(gap.tobytes()).hexdigest(),
                      'masks': [{'member': r['mask'], 'sha256': r['mask_sha256'],
                                 'type': 'main_cells' if r['annotation_suffix'] is None else 'detached_cells'} for r in rows],
                      'measurements': scratch_morphology(gap, pixels),
                      'raw_image_constant': bool(pixels.min() == pixels.max()),
                      'raw_image_minimum': int(pixels.min()), 'raw_image_maximum': int(pixels.max()),
                      'admission': 'NOT_ADMITTED', 'biological_parent_id': None, 'physical_time': None,
                      'measurement_status': 'candidate_from_published_annotation_convention'}
            records.append(record)
            if index in selected:
                thumb = np.asarray(Image.fromarray(pixels).resize((320, 240), Image.Resampling.BILINEAR))
                outline = np.asarray(Image.fromarray(gap).resize((320, 240), Image.Resampling.NEAREST))
                panels.append((index, name, thumb, outline, record['measurements']['gap_area_fraction']))
            if (index + 1) % 50 == 0:
                print(f'Measured {index + 1}/{len(names)} fully annotated frames', flush=True)
    args.output.mkdir(parents=True)
    result = {'status': 'candidate_endpoints_constructed_not_admitted',
              'utc': datetime.now(timezone.utc).isoformat(), 'source_paper': PAPER,
              'accessed_author_copy': AUTHOR_COPY, 'source_section': 'Records and Storage / WHAD Records',
              'annotation_contract': 'White pixels represent cells. Union main-cell and detached-cell masks; take their complement for candidate empty-gap area.',
              'archive_sha256': summary['archive_sha256'],
              'structural_summary_sha256': hashlib.sha256((args.structural_audit / 'summary.json').read_bytes()).hexdigest(),
              'mask_inventory_sha256': hashlib.sha256(inventory_path.read_bytes()).hexdigest(),
              'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'endpoint_module_sha256': hashlib.sha256(Path('src/ca_jepa/endpoints.py').read_bytes()).hexdigest(),
              'measured_frames': len(records), 'filename_sequences_with_annotations': len({x['filename_sequence'] for x in records}),
              'constant_annotated_frames': sum(x['raw_image_constant'] for x in records),
              'annotated_frames_by_cell_line': dict(Counter(x['image_member'].split('/')[2] for x in records)),
              'contact_sheet_sampling': 'Twelve evenly spaced indices in sorted image-member order; display only, not blinded accuracy scoring',
              'claim_boundary': 'Source-convention endpoint engineering, not segmentation accuracy or a forecasting experiment. Physical calibration, frame-time mapping, biological parents, overlap and independent annotation review remain unresolved.'}
    (args.output / 'endpoints.json').write_text(json.dumps(records, indent=2, allow_nan=False) + '\n')
    (args.output / 'summary.json').write_text(json.dumps(result, indent=2) + '\n')
    fig, axes = plt.subplots(3, 4, figsize=(14, 9), layout='constrained')
    for ax, (index, name, pixels, gap, area) in zip(axes.flat, panels):
        ax.imshow(pixels, cmap='gray', vmin=0, vmax=255)
        if gap.any() and not gap.all():
            ax.contour(gap, levels=[.5], colors=['#f16b50'], linewidths=.7)
        ax.set_title(f"#{index} · {name.split('/')[2]} · gap {area:.3f}", fontsize=10)
        ax.axis('off')
    fig.suptitle('WHAD annotation conversion: image and candidate gap boundary', fontsize=16)
    fig.supxlabel('Red outlines: complement of unioned cell masks. Twelve deterministic examples; no blinded quality score.\n'
                  'Source: Iheme et al. (2024), DOI 10.1109/IEEEDATA.2024.3481394, CC BY 4.0. Biological admission remains pending.', fontsize=10)
    fig.savefig(args.output / 'annotation_contact_sheet.png', dpi=150)
    plt.close(fig)
    (args.output / 'contact_sheet_members.json').write_text(json.dumps(
        [{'index': i, 'image_member': n} for i, n, *_ in panels], indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
