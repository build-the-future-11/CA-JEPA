#!/usr/bin/env python3
"""Bind the exact source/evidence handoff and verify every archived byte."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/portfolio_execution_20261202'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, data):
    with path.open('x') as stream:
        json.dump(data, stream, indent=2)
        stream.write('\n')


def main():
    sources = [
        'src/ca_jepa/work_ledger.py', 'src/ca_jepa/video_benchmark_adapter.py',
        'tests/test_work_ledger.py', 'tests/test_video_benchmark_adapter.py',
        'scripts/prepare_official_video_benchmark.py', 'scripts/execute_portfolio_diagnostics.py',
        'scripts/recover_official_video_sources.py', 'scripts/reconcile_portfolio_paths.py',
        'scripts/audit_official_video_preflight.py', 'scripts/finalize_portfolio_execution.py',
        'scripts/package_portfolio_execution.py', 'docs/portfolio_20261202/build_checklist.py',
        'docs/ALL_PROJECTS_MEGACHECKLIST_20261202.md', 'docs/PORTFOLIO_EXECUTION_20261202.md',
        'docs/PROJECT_MEGACHECKLIST_20261202.json',
        'docs/portfolio_20261202/ALL_PROJECTS_MEGACHECKLIST.json',
    ]
    snapshots = OUT / 'source_snapshot'
    snapshots.mkdir(exist_ok=False)
    bound = []
    for name in sources:
        destination = snapshots / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, destination)
        if sha(ROOT / name) != sha(destination):
            raise ValueError('Source changed during snapshot: ' + name)
        bound.append({'source': name, 'snapshot': str(destination.relative_to(OUT)),
                      'sha256': sha(destination)})
    write(OUT / 'SOURCE_SNAPSHOT_MANIFEST.json', {
        'sources': bound, 'note': 'Exact current source snapshot; contains earlier work as well as this pass. Not a commit or proof that all lines were newly authored.'})
    files = [p for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts]
    manifest = {'created_utc': datetime.now(timezone.utc).isoformat(),
                'files': [{'path': str(p.relative_to(OUT)), 'bytes': p.stat().st_size,
                           'sha256': sha(p)} for p in files],
                'full_request_complete': False, 'independent_backup': False,
                'scope': 'Byte identity of local evidence and source snapshot; not scientific efficacy or independent replication'}
    manifest_path = OUT / 'EXECUTION_MANIFEST.json'
    write(manifest_path, manifest)
    files.append(manifest_path)
    output = ROOT / 'output/portfolio'
    output.mkdir(parents=True, exist_ok=True)
    archive = output / 'PORTFOLIO_EXECUTION_20261202.zip'
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED) as bundle:
        for p in files:
            bundle.write(p, p.relative_to(OUT))
    with zipfile.ZipFile(archive) as bundle:
        if len(bundle.infolist()) != len(files) or len(set(bundle.namelist())) != len(files):
            raise ValueError('Duplicate or missing archive entries')
        for row in manifest['files']:
            if hashlib.sha256(bundle.read(row['path'])).hexdigest() != row['sha256']:
                raise ValueError('Archive hash mismatch: ' + row['path'])
        if hashlib.sha256(bundle.read('EXECUTION_MANIFEST.json')).hexdigest() != sha(manifest_path):
            raise ValueError('Archive manifest mismatch')
    receipt = {'status': 'PASS', 'archive': str(archive), 'bytes': archive.stat().st_size,
               'sha256': sha(archive), 'content_files_verified': len(manifest['files']),
               'archive_entries': len(files), 'manifest_sha256': sha(manifest_path),
               'full_request_complete': False, 'independent_backup': False,
               'note': 'Receipt is external to the sealed archive; source and prior-checklist snapshots are included.'}
    write(OUT / 'ARCHIVE_VERIFICATION.json', receipt)
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
