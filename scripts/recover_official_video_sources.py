#!/usr/bin/env python3
"""Recover pinned official runtime source; verify Git blobs before local storage."""
import hashlib
import argparse
import io
import json
from pathlib import Path, PurePosixPath
import tarfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / 'results/remaining_work_execution_20261201'
OUT = ROOT / 'results/portfolio_execution_20261202/official_sources'
REPOS = {'OpenSTL': 'chengtan9907/OpenSTL', 'PredFormer': 'yyyujintang/PredFormer'}


def main():
    global OUT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=OUT)
    OUT = parser.parse_args().output.resolve()
    OUT.mkdir(exist_ok=False)
    reports = []
    for family, repo in REPOS.items():
        tree_path = OLD / f'{family}_tree.json'
        tree = json.loads(tree_path.read_text())
        if tree['truncated']:
            raise ValueError('Cannot verify an incomplete Git tree')
        wanted = {r['path']: r for r in tree['tree'] if r['type'] == 'blob' and
                  ((r['path'].startswith('openstl/') and r['path'].endswith('.py')) or
                   r['path'] in ['LICENSE', 'README.md', 'environment.yml', 'setup.py', 'requirements.txt'] or
                   r['path'].startswith('configs/mmnist/'))}
        url = f'https://codeload.github.com/{repo}/tar.gz/{tree["sha"]}'
        report = {'family': family, 'repository': repo, 'revision': tree['sha'], 'url': url,
                  'tree_sha256': hashlib.sha256(tree_path.read_bytes()).hexdigest(), 'files': [], 'status': 'STARTED'}
        try:
            with urllib.request.urlopen(url, timeout=30) as response:
                payload = response.read(20*1024**2+1)
            if len(payload) > 20*1024**2:
                raise ValueError('Archive exceeds the declared 20 MiB limit')
            report['archive_sha256'] = hashlib.sha256(payload).hexdigest()
            with tarfile.open(fileobj=io.BytesIO(payload), mode='r:gz') as archive:
                for member in archive:
                    parts = PurePosixPath(member.name).parts
                    relative = '/'.join(parts[1:])
                    if relative not in wanted:
                        continue
                    if not member.isfile() or '..' in parts or PurePosixPath(member.name).is_absolute():
                        raise ValueError('Invalid archive member')
                    expected = wanted[relative]
                    if member.size != expected['size'] or member.size > 1024**2:
                        raise ValueError('Unexpected source size')
                    content = archive.extractfile(member).read()
                    blob = hashlib.sha1(f'blob {len(content)}\0'.encode()+content).hexdigest()
                    if blob != expected['sha']:
                        raise ValueError('Git blob mismatch: '+relative)
                    target = OUT / family / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with target.open('xb') as stream:
                        stream.write(content)
                    report['files'].append({'path': relative, 'bytes': len(content), 'git_blob': blob,
                                            'sha256': hashlib.sha256(content).hexdigest()})
            if {r['path'] for r in report['files']} != set(wanted):
                raise ValueError('Incomplete source recovery')
            report['status'] = 'PINNED_SOURCE_RECOVERED'
        except Exception as exc:
            report['status'] = 'FAILED'
            report['error'] = type(exc).__name__ + ': ' + str(exc)
        reports.append(report)
    receipt = {'source_recovery': reports, 'architectures_executed': False, 'official_fits': 0,
               'redistribution': 'Local source recovery only; no new permission or license inferred.'}
    (OUT / 'RECOVERY.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps([{'family': r['family'], 'status': r['status'], 'files': len(r['files']),
                       'error': r.get('error')} for r in reports], indent=2))
    if any(r['status'] == 'FAILED' for r in reports):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
