#!/usr/bin/env python3
"""Verify the acquired WHAD archive; byte integrity does not admit biology."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import zipfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--record', type=Path, required=True)
    parser.add_argument('--remote-inventory', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    record = json.loads(args.record.read_text())
    expected = next(item for item in record['files'] if item['key'] == 'whad_camad.zip')
    if args.archive.stat().st_size != expected['size']:
        raise ValueError('Archive size differs from the publisher record')
    md5, sha = hashlib.md5(), hashlib.sha256()
    with args.archive.open('rb') as stream:
        while block := stream.read(8 * 1024 * 1024):
            md5.update(block)
            sha.update(block)
    if 'md5:' + md5.hexdigest() != expected['checksum']:
        raise ValueError('Publisher MD5 mismatch')
    print('Publisher size/MD5 verified; checking every ZIP member CRC', flush=True)
    files, unsafe = [], []
    with zipfile.ZipFile(args.archive) as archive:
        for member in archive.infolist():
            name = PurePosixPath(member.filename.replace('\\', '/'))
            if name.is_absolute() or '..' in name.parts or (name.parts and ':' in name.parts[0]):
                unsafe.append(member.filename)
            files.append({'path': member.filename, 'bytes': member.file_size,
                          'compressed_bytes': member.compress_size})
        bad_member = archive.testzip()
    remote = json.loads(args.remote_inventory.read_text())['files']
    counts = Counter(x['path'] for x in files if not x['path'].endswith('/'))
    duplicate_names = [name for name, count in counts.items() if count > 1]
    actual_index = {x['path']: (x['bytes'], x['compressed_bytes']) for x in files}
    remote_index = {x['path']: (x['bytes'], x['compressed_bytes']) for x in remote}
    result = {'status': 'raw_archive_verified_not_admitted', 'utc': datetime.now(timezone.utc).isoformat(),
              'archive': str(args.archive.resolve()), 'bytes': args.archive.stat().st_size,
              'publisher_record_id': record['id'], 'publisher_md5': md5.hexdigest(),
              'local_sha256': sha.hexdigest(), 'all_zip_member_crc_passed': bad_member is None,
              'bad_crc_member': bad_member, 'unsafe_paths': unsafe,
              'duplicate_member_names': duplicate_names,
              'matches_prior_remote_inventory': actual_index == remote_index,
              'entries': len(files), 'extension_counts': dict(Counter(Path(x['path']).suffix.lower() for x in files)),
              'files': files, 'admission': 'NOT_ADMITTED',
              'remaining': ['authoritative experiment/plate/well/field mapping',
                            'endpoint and annotation review', 'declared cross-dataset clock compatibility'],
              'claim_boundary': 'Complete source byte integrity only; no independent biological validation or WHAD forecasting experiment has run.'}
    if bad_member or unsafe or duplicate_names or actual_index != remote_index:
        result['status'] = 'archive_audit_requires_review'
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'files'}, indent=2))
    if result['status'] != 'raw_archive_verified_not_admitted':
        raise RuntimeError('Archive audit requires review before further use')


if __name__ == '__main__':
    main()
