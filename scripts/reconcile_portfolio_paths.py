#!/usr/bin/env python3
"""Rebind historical paths through documented relocations and exact registry keys."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOL = ROOT.parent
OUT = ROOT / 'results/portfolio_execution_20261202'
ROUTE_SOURCE = VOL / 'Build/research_review_2026-11-18/collect_review.py'
INVENTORY = VOL / 'Build/research_review_2026-11-18/review_inventory.json'
# Exact mappings inspected in ROUTE_SOURCE; existence is checked again below.
RELOCATIONS = {
    str(VOL / 'GitHub-Every-Repo'): str(VOL / 'GitHubRepos/Old-Stuff/Everything Else/GitHub-Every-Repo'),
    str(VOL / 'Research_Wave'): str(VOL / 'Build/Research Waves/Collections/Research_Wave'),
    str(VOL / 'Research-Wave-3'): str(VOL / 'Build/Research Waves/Collections/Research-Wave-3'),
    str(VOL / 'World-Series'): str(VOL / 'Build/Research Waves/Collections/World-Series'),
    str(VOL / 'BU1LD_RESEARCH_PUBLICATION_SYSTEM'): str(VOL / 'Build/Publications/BU1LD_RESEARCH_PUBLICATION_SYSTEM'),
    str(VOL / 'Research_Publication_2026-11-03'): str(VOL / 'Build/Publications/Research_Publication_2026-11-03'),
    str(VOL / 'research_publication_26'): str(VOL / 'Build/Publications/research_publication_26'),
    '/Users/ryan/Documents/ChatGPT/new research wave': str(VOL / 'Build/Research Waves/ChatGPT - New Research Wave'),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    source = OUT / 'IDENTITY_BINDINGS.json'
    d = json.loads(source.read_text())
    inventory = json.loads(INVENTORY.read_text())
    by_key = defaultdict(list)
    for r in inventory['records']:
        by_key[r['group'], r['id']].append(r)
    routes = []
    for route in d['build_routes']:
        matches = by_key[route['group'], route['source_id']]
        result = {**route, 'retained_source_routes': [], 'route_evidence': str(INVENTORY)}
        if len(matches) != 1:
            result['current_route_status'] = 'AMBIGUOUS_OR_MISSING_EXACT_KEY'
        else:
            match = matches[0]
            roots = match.get('resolved_roots', [])
            result['retained_source_routes'] = [{'path': p, 'exists': Path(p).exists(),
                                                'resolved_path': str(Path(p).resolve())} for p in roots]
            result['record_kind'] = match.get('record_kind')
            result['current_route_status'] = ('CURRENT_LOCAL_SOURCE_ROUTE' if any(Path(p).exists() for p in roots)
                                               else 'EXACT_RECORD_NO_CURRENT_LOCAL_ROOT')
        routes.append(result)
    amendments, unresolved = [], []
    for r in d['missing_source_paths']:
        candidates = []
        for old, new in RELOCATIONS.items():
            if r['path'] == old or r['path'].startswith(old + '/'):
                p = Path(new + r['path'][len(old):])
                if p.exists():
                    candidates.append({'path': str(p), 'resolved_path': str(p.resolve()), 'relocation_prefix': old})
        if len(candidates) == 1:
            amendments.append({**r, 'current_source': candidates[0], 'status': 'RELOCATED_PATH_RESOLVED'})
        else:
            unresolved.append({**r, 'status': 'PATH_UNRESOLVED_NOT_PROOF_OF_MISSING_PROJECT'})
    report = {'status': 'EXACT_ROUTE_RECONCILIATION_COMPLETE', 'routes': routes,
              'route_counts': dict(Counter(r['current_route_status'] for r in routes)),
              'historical_missing_path_observations': len(d['missing_source_paths']),
              'documented_relocations_resolved': len(amendments), 'relocations': amendments,
              'unresolved_path_count': len(unresolved), 'unresolved_paths': unresolved,
              'source_hashes': {str(p): sha(p) for p in (source, INVENTORY, ROUTE_SOURCE)},
              'source_repositories_mutated': False, 'distinct_project_count': None,
              'note': 'Exact group+ID joins retain aliases and terminal versions; current path existence is not a scientific result or authority adjudication.'}
    with (OUT / 'PATH_RECONCILIATION.json').open('x') as stream:
        json.dump(report, stream, indent=2)
        stream.write('\n')
    print(json.dumps({k: report[k] for k in ['status', 'route_counts', 'historical_missing_path_observations',
                                            'documented_relocations_resolved', 'unresolved_path_count']}, indent=2))


if __name__ == '__main__':
    main()
