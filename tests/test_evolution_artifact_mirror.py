"""Regression checks for study recovery without altering retained evidence."""
import json
from pathlib import Path
import subprocess
import sys


SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/mirror_evolution_artifacts.py'


def roots(tmp_path):
    source = tmp_path / 'runtime' / 'evolution_20261126'
    target = tmp_path / 'project' / 'evolution_20261126'
    source.mkdir(parents=True)
    target.mkdir(parents=True)
    return source, target


def test_mirror_verifies_direct_project_aliases_without_copying(tmp_path):
    source, target = roots(tmp_path)
    for name, value in [('checkpoint.pt', b'trusted test fixture'),
                        ('runtime_artifact_sync.json', b'{"status":"running"}')]:
        (target / name).write_bytes(value)
        (source / name).symlink_to(target / name)
    (source / 'receipt.json').write_text('{"fixture":true}')
    result = subprocess.run([sys.executable, str(SCRIPT), str(source), str(target)],
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    receipt = json.loads((target / 'artifact_mirror_verification.json').read_text())
    assert receipt['status'] == 'verified'
    assert set(receipt['verified_in_place']) == {'checkpoint.pt', 'runtime_artifact_sync.json'}
    assert receipt['files_verified'] == 3
    assert (source / 'checkpoint.pt').is_symlink()
    assert not (target / 'checkpoint.pt').is_symlink()
    assert (target / 'checkpoint.pt').read_bytes() == b'trusted test fixture'
    assert (target / 'receipt.json').read_text() == '{"fixture":true}'


def test_mirror_refuses_differing_immutable_artifacts(tmp_path):
    source, target = roots(tmp_path)
    (source / 'checkpoint.pt').write_bytes(b'incoming test fixture')
    (target / 'checkpoint.pt').write_bytes(b'retained test fixture')
    result = subprocess.run([sys.executable, str(SCRIPT), str(source), str(target)],
                            capture_output=True, text=True)
    assert result.returncode != 0
    assert 'Immutable evidence differs; no overwrite' in result.stderr
    assert (target / 'checkpoint.pt').read_bytes() == b'retained test fixture'
    assert not (target / 'artifact_mirror_verification.json').exists()
