#!/usr/bin/env python3
"""Inventory WHAD masks and filename joins without inventing biological metadata."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import zipfile

import numpy as np
from PIL import Image
import tifffile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--archive-audit', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    audit = json.loads(args.archive_audit.read_text())
    if (audit['status'] != 'raw_archive_verified_not_admitted'
            or audit['archive'] != str(args.archive.resolve())
            or audit['bytes'] != args.archive.stat().st_size):
        raise ValueError('A completed integrity audit for this archive is required')
    if args.output.exists():
        raise FileExistsError('Use a new immutable audit output directory')
    args.output.mkdir(parents=True)
    masks, raw, headers, nested = [], [], {}, []
    sequences = defaultdict(list)
    with zipfile.ZipFile(args.archive) as archive:
        names = set(archive.namelist())
        excluded = sorted(n for n in names if any(
            p.startswith('._') or p == '__MACOSX' for p in PurePosixPath(n).parts))
        for name in sorted(names - set(excluded)):
            if name.startswith('whad/images/') and name.endswith('.tif'):
                match = re.search(r'_t(\d+)(?=_|\.)', name)
                frame = {'member': name, 'filename_frame_index': int(match[1]) if match else None}
                raw.append(frame)
                key = name[:match.start(1)] + '*' + name[match.end(1):] if match else name
                sequences[key].append(frame)
            if name.startswith('whad/masks/') and name.endswith('.zip'):
                with zipfile.ZipFile(io.BytesIO(archive.read(name))) as inner:
                    nested.append({'member': name, 'entries': len(inner.infolist()),
                                   'extensions': dict(Counter(PurePosixPath(x.filename).suffix for x in inner.infolist())),
                                   'members': inner.namelist(), 'crc_failure': inner.testzip(),
                                   'role': 'Unparsed ROI annotations; not silently counted as PNG masks or wound-area labels'})
            if not (name.startswith('whad/masks/') and name.endswith('.png')):
                continue
            match = re.search(r'_mask(?:_([A-Za-z]\d+))?\.png$', name)
            candidate = (re.sub(r'_mask(?:_[A-Za-z]\d+)?\.png$', '.tif', name)
                         .replace('whad/masks/', 'whad/images/', 1))
            payload = archive.read(name)
            with Image.open(io.BytesIO(payload)) as image:
                values = np.asarray(image)
                unique, counts = np.unique(values, return_counts=True)
                row = {'mask': name, 'mask_sha256': hashlib.sha256(payload).hexdigest(),
                       'image_candidate': candidate if candidate in names else None,
                       'annotation_suffix': match[1] if match else 'UNPARSED',
                       'mode': image.mode, 'shape': list(values.shape),
                       'value_counts': {str(int(v)): int(c) for v, c in zip(unique, counts)},
                       'binary_0_255': set(unique.tolist()) <= {0, 255},
                       'nonzero_fraction': float(np.count_nonzero(values) / values.size),
                       'label_semantics': 'Not established by this structural audit; nonzero fraction is not yet a wound-area endpoint'}
            masks.append(row)
        # The first and last frames of every filename-derived sequence are a deterministic
        # metadata sample, not a biological split or an outcome-based selection.
        for number, (key, frames) in enumerate(sorted(sequences.items()), 1):
            ordered = sorted(frames, key=lambda r: (r['filename_frame_index'] is None,
                                                   r['filename_frame_index'] or 0, r['member']))
            headers[key] = []
            for frame in [ordered[0], ordered[-1]] if len(ordered) > 1 else ordered:
                payload = archive.read(frame['member'])
                with tifffile.TiffFile(io.BytesIO(payload)) as image:
                    page = image.pages[0]
                    pixels = page.asarray()
                    headers[key].append({'sample_member': frame['member'], 'sha256': hashlib.sha256(payload).hexdigest(),
                                         'shape': list(page.shape), 'dtype': str(page.dtype),
                                         'pixel_minimum': int(pixels.min()), 'pixel_maximum': int(pixels.max()),
                                         'pixel_mean': float(pixels.mean()), 'pixel_sd': float(pixels.std()),
                                         'constant_image': bool(pixels.min() == pixels.max()),
                                         'tags': {tag: str(page.tags[tag].value) for tag in
                                                  ['ImageDescription', 'DateTime', 'Software', 'XResolution',
                                                   'YResolution', 'ResolutionUnit'] if tag in page.tags},
                                         'ome_metadata': image.ome_metadata, 'imagej_metadata': image.imagej_metadata})
            if number % 25 == 0:
                print(f'Inspected {number}/{len(sequences)} deterministic sequence headers', flush=True)
    by_image = defaultdict(list)
    for mask in masks:
        if mask['image_candidate']:
            by_image[mask['image_candidate']].append(mask['mask'])
    sequence_rows = []
    for key, frames in sorted(sequences.items()):
        indices = [r['filename_frame_index'] for r in frames]
        sequence_rows.append({'filename_sequence': key, 'frames': len(frames),
                              'indices': sorted(x for x in indices if x is not None),
                              'unknown_indices': indices.count(None),
                              'images_with_png_masks': sum(r['member'] in by_image for r in frames),
                              'laboratory_id': None, 'biological_parent_id': None,
                              'plate_id': None, 'well_id': None, 'verified_time_unit': None,
                              'admission': 'NOT_ADMITTED', 'header_sample': headers[key]})
    sampled_headers = [row for sequence in headers.values() for row in sequence]
    result = {'status': 'structural_mask_join_audit_not_biological_admission',
              'utc': datetime.now(timezone.utc).isoformat(),
              'archive_sha256': audit['local_sha256'],
              'archive_audit_sha256': hashlib.sha256(args.archive_audit.read_bytes()).hexdigest(),
              'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'scratch_tiff_frames': len(raw), 'standalone_png_masks': len(masks),
              'filename_derived_sequences': len(sequences), 'joined_masks': sum(x['image_candidate'] is not None for x in masks),
              'unique_images_with_png_masks': len(by_image),
              'images_with_multiple_mask_files': {k: v for k, v in by_image.items() if len(v) > 1},
              'binary_mask_count': sum(x['binary_0_255'] for x in masks),
              'mask_shapes': dict(Counter(str(x['shape']) for x in masks)),
              'excluded_metadata_members': excluded, 'nested_annotations': nested,
              'sampled_headers': len(sampled_headers),
              'samples_with_datetime': sum('DateTime' in x['tags'] for x in sampled_headers),
              'samples_with_description': sum('ImageDescription' in x['tags'] for x in sampled_headers),
              'constant_first_or_last_images': [x['sample_member'] for x in sampled_headers if x['constant_image']],
              'claim_boundary': 'Filename joins and headers are structural evidence only. Annotation suffixes, foreground polarity, biological identity and clock mapping require source verification. No model was fit or evaluated on WHAD.'}
    for filename, data in [('summary.json', result), ('mask_inventory.json', masks),
                           ('sequence_inventory.json', sequence_rows), ('image_inventory.json', raw)]:
        (args.output / filename).write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k not in
                      ['images_with_multiple_mask_files', 'nested_annotations', 'excluded_metadata_members']}, indent=2))


if __name__ == '__main__':
    main()
