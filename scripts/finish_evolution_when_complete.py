#!/usr/bin/env python3
"""Wait for the current study's existing queues, then verify its retained package."""
from datetime import datetime, timezone
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--queue-states', nargs='+', default=['safe_seed_split.json', 'finetune_seed_split.json', 'two_worker_tail.json'])
    parser.add_argument('--state-stem', default='finalization_worker')
    args = parser.parse_args()
    project = Path('/Volumes/PRO-BLADE/Stanford-Ben')
    runtime = Path('/private/tmp/ca_jepa_evolution_20261126')
    source = runtime / 'results/evolution_20261126'
    destination = project / 'results/evolution_20261126'
    claim = destination / (args.state_stem + '_claim')
    claim.mkdir(exist_ok=False)
    state_path = destination / (args.state_stem + '.json')
    state = {'status': 'waiting_for_existing_queues', 'pid': os.getpid(),
             'started_utc': datetime.now(timezone.utc).isoformat(), 'commands': []}
    state_path.write_text(json.dumps(state, indent=2) + '\n')
    queues = args.queue_states
    try:
        while True:
            try:
                states = {name: json.loads((source / name).read_text()) for name in queues}
            except json.JSONDecodeError:
                time.sleep(2)
                continue
            if any(value.get('status') == 'failed' for value in states.values()):
                raise RuntimeError('Existing queue failed; manual evidence review required')
            if all(value.get('status') == 'completed' for value in states.values()):
                break
            time.sleep(5)
        state['queue_statuses'] = {name: value['status'] for name, value in states.items()}
        state['status'] = 'mirroring_and_verifying'
        state_path.write_text(json.dumps(state, indent=2) + '\n')
        commands = [
            [sys.executable, 'scripts/mirror_evolution_artifacts.py', str(source), str(destination)],
            [sys.executable, 'scripts/finalize_evolution_campaign.py', str(destination),
             '--dataset', str(project / 'data/public/processed_index_256')],
        ]
        for command in commands:
            subprocess.run(command, cwd=project, check=True,
                           env=dict(os.environ, PYTHONPATH=str(project / 'src'),
                                    MPLCONFIGDIR='/private/tmp/ca_jepa_mplcache',
                                    OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1'))
            state['commands'].append({'command': command, 'return_code': 0})
            state_path.write_text(json.dumps(state, indent=2) + '\n')
        verification = json.loads((destination / 'final_verification.json').read_text())
        if verification['status'] != 'completed_development_package_verified' or verification['valid_runs'] != 50:
            raise RuntimeError('Final verification did not certify the complete development package')
        state.update(status='package_verified_visual_review_pending',
                     finished_utc=datetime.now(timezone.utc).isoformat())
    except Exception as error:
        state.update(status='failed_requires_review', error=f'{type(error).__name__}: {error}',
                     stopped_utc=datetime.now(timezone.utc).isoformat())
        state_path.write_text(json.dumps(state, indent=2) + '\n')
        raise
    state_path.write_text(json.dumps(state, indent=2) + '\n')
    print(json.dumps(state, indent=2), flush=True)


if __name__ == '__main__':
    main()
