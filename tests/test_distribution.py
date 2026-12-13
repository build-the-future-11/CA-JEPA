from __future__ import annotations

import json
from pathlib import Path

import pytest

from ca_jepa.distribution import audit_distribution, build_distribution, load_policy


def policy(path: Path) -> dict[str, object]:
    value = {
        "schema_version": 1,
        "include_globs": ["README.md", "REPRODUCE.md", "MANIFEST.json", "src/**"],
        "deny_globs": ["**/__pycache__/**", "**/*.eml", "**/*.pem", "**/*.pyc"],
        "secret_patterns": ["PRIVATE_TOKEN=[A-Za-z0-9]+"],
        "required_files": ["README.md", "REPRODUCE.md", "MANIFEST.json"],
    }
    path.write_text(json.dumps(value))
    return value


def test_build_distribution_uses_allowlist_and_refuses_overwrite(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    for name in ("README.md", "REPRODUCE.md", "MANIFEST.json"):
        (source / name).write_text(name)
    (source / "src").mkdir()
    (source / "src/model.py").write_text("model = True")
    (source / "src/__pycache__").mkdir()
    (source / "src/__pycache__/model.pyc").write_bytes(b"generated")
    (source / "private.eml").write_text("private")
    policy_path = tmp_path / "policy.json"
    policy(policy_path)
    destination = tmp_path / "public"

    report = build_distribution(source, destination, load_policy(policy_path))

    assert report["status"] == "passed"
    assert (destination / "src/model.py").is_file()
    assert not (destination / "src/__pycache__/model.pyc").exists()
    assert not (destination / "private.eml").exists()
    with pytest.raises(FileExistsError):
        build_distribution(source, destination, load_policy(policy_path))


def test_audit_fails_on_denied_path_secret_and_missing_required(tmp_path: Path) -> None:
    root = tmp_path / "candidate"
    root.mkdir()
    (root / "README.md").write_text("PRIVATE_TOKEN=abcdef")
    (root / "leak.pem").write_text("not really a key")
    policy_path = tmp_path / "policy.json"
    policy(policy_path)

    report = audit_distribution(root, load_policy(policy_path))

    assert report["status"] == "failed"
    reasons = {problem["reason"] for problem in report["problems"]}
    assert "denied_path" in reasons
    assert "secret_pattern:PRIVATE_TOKEN=[A-Za-z0-9]+" in reasons
    assert "missing_required_file" in reasons
