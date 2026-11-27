#!/usr/bin/env python3
"""Complete four retained study slots serially, writing artifacts to the project drive."""
from datetime import datetime, timezone
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time


GIB = 1024**3


def capacity_admitted(disk_free, swap_free, memory_free_percent):
    """Allow one external-output fit without counting occupied swap as free."""
    return (disk_free >= .5 * GIB and disk_free + swap_free >= 2 * GIB
            and memory_free_percent >= 25)


def resource_snapshot(runtime):
    swap_text = subprocess.check_output(['sysctl', 'vm.swapusage'], text=True)
    memory_text = subprocess.check_output(['memory_pressure', '-Q'], text=True)
    swap = re.search(r'free\s*=\s*([0-9.]+)([KMGT])', swap_text)
    memory = re.search(r'System-wide memory free percentage:\s*([0-9.]+)%', memory_text)
    if swap is None or memory is None:
        raise RuntimeError('Cannot verify launch capacity')
    return {'internal_free_bytes': shutil.disk_usage(runtime).free,
            'unused_allocated_swap_bytes': float(swap[1]) * 1024**('KMGT'.index(swap[2]) + 1),
            'memory_free_percent': float(memory[1]), 'swap_observation': swap_text.strip(),
            'memory_observation': memory_text.strip(),
            'observed_utc': datetime.now(timezone.utc).isoformat()}


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        while block := stream.read(1024 * 1024):
            h.update(block)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resume', action='store_true')
    args = parser.parse_args()
    runtime = Path('/private/tmp/ca_jepa_evolution_20261126')
    relative_root = Path('results/evolution_20261126')
    internal = runtime / relative_root
    project = Path('/Volumes/PRO-BLADE/Stanford-Ben') / relative_root
    claim = project / 'final_four_serial_claim'
    jobs = [
        {'suite': 'matrix', 'method': 'safe_residual_ca_jepa', 'seed': 51},
        {'suite': 'matrix', 'method': 'safe_residual_ca_jepa', 'seed': 71},
        {'suite': 'matrix', 'method': 'evolved_safe_ca_jepa', 'seed': 71},
        {'suite': 'matrix_repaired_v2', 'method': 'bounded_temporal_ca_jepa', 'seed': 71},
    ]
    state_path = project / 'final_four_serial.json'
    if args.resume:
        state = json.loads(state_path.read_text())
        try:
            os.kill(state['pid'], 0)
        except ProcessLookupError:
            pass
        else:
            raise RuntimeError('Previous scheduler must be stopped before resuming')
        if state['status'] != 'waiting_for_capacity' or any(job.get('status') == 'running' for job in state['jobs']):
            raise RuntimeError('Resume is limited to a retained idle queue')
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        archive = project / 'serial_resume_history' / stamp
        archive.mkdir(parents=True, exist_ok=False)
        shutil.copy2(state_path, archive / state_path.name)
        claim.rename(archive / claim.name)
        state.setdefault('resume_history', []).append({'previous_pid': state['pid'], 'state_archive': str(archive)})
        state['pid'] = os.getpid()
        jobs = state['jobs']
    else:
        state = {'status': 'waiting_for_capacity', 'pid': os.getpid(), 'jobs': jobs,
             'started_utc': datetime.now(timezone.utc).isoformat(), 'max_concurrent_fits': 1,
             'output_location': str(project),
             'unchanged': 'Frozen training source, original seed, configuration, complete data hash and qualified runtime projection',
             'supersedes': ['failed safe auxiliary partition', 'unlaunched two-worker temporal tail']}
    claim.mkdir(exist_ok=False)
    state.pop('minimum_internal_free_bytes', None)
    state['resource_policy'] = {'minimum_internal_free_bytes': int(.5 * GIB),
        'minimum_internal_plus_unused_allocated_swap_bytes': 2 * GIB,
        'minimum_reported_memory_free_percent': 25, 'max_concurrent_fits': 1,
        'rationale': 'Runtime and outputs are external. Count unused allocated swap, never occupied swap, alongside disk headroom. Preserve a disk floor and memory-availability check.'}
    state['scheduler_script_sha256'] = digest(Path(__file__))
    alias = internal / state_path.name
    if args.resume:
        if not alias.is_symlink() or alias.resolve() != state_path.resolve():
            raise RuntimeError('Retained serial-state alias differs')
    else:
        if alias.exists() or alias.is_symlink():
            raise FileExistsError('Serial-state alias already exists')
        alias.symlink_to(state_path)

    def save():
        state['updated_utc'] = datetime.now(timezone.utc).isoformat()
        temporary = state_path.with_suffix('.tmp')
        temporary.write_text(json.dumps(state, indent=2) + '\n')
        temporary.replace(state_path)

    save()
    try:
        for job in jobs:
            if job.get('status') == 'completed':
                folder = project / job['suite'] / job['method'] / f"seed_{job['seed']}"
                receipt = json.loads((folder / 'receipt.json').read_text())
                if receipt['status'] != 'completed' or receipt['checkpoint_sha256'] != digest(folder / 'checkpoint.pt'):
                    raise RuntimeError('Retained completed slot failed verification')
                continue
            while True:
                observed = resource_snapshot(runtime)
                state['resource_observation'] = observed
                if capacity_admitted(observed['internal_free_bytes'], observed['unused_allocated_swap_bytes'],
                                     observed['memory_free_percent']):
                    break
                state['status'] = 'waiting_for_capacity'
                save()
                time.sleep(5)
            if shutil.disk_usage(project).free < 1024**3:
                raise RuntimeError('Project output drive lacks headroom')
            relative = Path(job['suite']) / job['method'] / f"seed_{job['seed']}"
            folder, link = project / relative, internal / relative
            if folder.exists() or link.exists() or link.is_symlink():
                raise FileExistsError(f'Pending slot already exists: {relative}')
            folder.mkdir(parents=True)
            link.symlink_to(folder, target_is_directory=True)
            corrected = job['suite'] == 'matrix_repaired_v2'
            config = 'configuration_repaired_v2.yaml' if corrected else 'configuration.yaml'
            source = 'repaired_source_v2' if corrected else 'frozen_source'
            command = [sys.executable, '-u', str(relative_root / 'run_window_equivalent.py'),
                       '--config', str(relative_root / config), '--dataset', 'data/public/processed_index_256',
                       '--output', str(relative_root / job['suite']), '--methods', job['method'],
                       '--seeds', str(job['seed'])]
            log_path = project / f"serial_{job['method']}_{job['seed']}.log"
            with log_path.open('x') as log:
                process = subprocess.Popen(command, cwd=runtime,
                                           env=dict(os.environ, PYTHONPATH=str(internal / source)),
                                           stdout=log, stderr=subprocess.STDOUT)
                job.update(pid=process.pid, status='running', command=command,
                           started_utc=datetime.now(timezone.utc).isoformat())
                state['status'] = 'running'
                save()
                print('START', relative, process.pid, flush=True)
                job['return_code'] = process.wait()
            if job['return_code']:
                raise RuntimeError(f'Serial slot failed and is retained: {relative}')
            receipt = json.loads((folder / 'receipt.json').read_text())
            if receipt['status'] != 'completed' or receipt['checkpoint_sha256'] != digest(folder / 'checkpoint.pt'):
                raise RuntimeError('Completed serial slot failed checkpoint verification')
            job.update(status='completed', checkpoint_sha256=receipt['checkpoint_sha256'],
                       finished_utc=datetime.now(timezone.utc).isoformat())
            save()
            print('DONE', relative, flush=True)
        state['status'] = 'completed'
        save()
    except Exception as error:
        state.update(status='failed', error=f'{type(error).__name__}: {error}')
        save()
        raise
    print(json.dumps(state, indent=2), flush=True)


if __name__ == '__main__':
    main()
