#!/usr/bin/env python3
"""Build a sanitized, self-verifying framework handoff.

Recovered third-party source is excluded. Only its pinned identity receipt and
retrieval instructions are distributed.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import zipfile


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "results/portfolio_execution_20261202"
FOLLOW = ROOT / "results/framework_followthrough_20261202"
OUTPUT = ROOT / "output/portfolio/CA_JEPA_FRAMEWORK_HANDOFF_20261202.zip"
RECEIPT = FOLLOW / "HANDOFF_ARCHIVE_RECEIPT.json"

EXCLUDED_EVIDENCE_DIRS = {"official_sources", "official_sources_attempt02"}
EXCLUDED_EVIDENCE_FILES = {
    "ARCHIVE_VERIFICATION.json",
    "ARCHIVE_VERIFICATION_ATTEMPT01.json",
    "EXECUTION_MANIFEST.json",
    "EXECUTION_MANIFEST_ATTEMPT01.json",
    "PACKAGING_RECONCILIATION.json",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> object:
    with path.open() as stream:
        return json.load(stream)


def add(files: dict[str, Path], archive_path: str, source: Path) -> None:
    if archive_path in files:
        raise ValueError(f"Duplicate archive path: {archive_path}")
    if not source.is_file():
        raise FileNotFoundError(source)
    files[archive_path] = source


def main() -> None:
    if OUTPUT.exists() or RECEIPT.exists():
        raise FileExistsError("Refusing to overwrite an existing handoff or receipt")

    recovery_path = EVIDENCE / "official_sources_attempt02/RECOVERY.json"
    recovery = load_json(recovery_path)
    identities = {
        "scope": "Pinned identities and file digests only; no recovered third-party source is included.",
        "architectures_executed": recovery["architectures_executed"],
        "official_fits": recovery["official_fits"],
        "redistribution": "Recovered source excluded from this handoff.",
        "source_recovery": recovery["source_recovery"],
    }
    identity_path = FOLLOW / "RECOVERY_IDENTITIES.json"
    identity_text = json.dumps(identities, indent=2, allow_nan=False) + "\n"
    if identity_path.exists():
        if identity_path.read_text() != identity_text:
            raise ValueError("Existing recovery identity receipt does not match the pinned source receipt")
    else:
        identity_path.write_text(identity_text)

    files: dict[str, Path] = {}
    add(files, "README.md", FOLLOW / "HANDOFF_README.md")
    add(files, "third_party/RETRIEVAL.md", FOLLOW / "THIRD_PARTY_RETRIEVAL.md")
    add(files, "third_party/RECOVERY_IDENTITIES.json", identity_path)
    add(files, "receipts/HOSTED_CI_RECEIPT.json", FOLLOW / "HOSTED_CI_RECEIPT.json")
    add(files, "receipts/LOCAL_TEST_RECEIPT.json", FOLLOW / "LOCAL_TEST_RECEIPT.json")

    state_files = [
        "research_state/PROJECT_CONTRACT.md",
        "research_state/README.md",
        "research_state/CLAIM_EVIDENCE.md",
        "research_state/GATES.md",
        "research_state/HANDOFF.md",
        "docs/PORTFOLIO_EXECUTION_20261202.md",
        "docs/PROJECT_MEGACHECKLIST_20261202.json",
        "docs/ALL_PROJECTS_MEGACHECKLIST_20261202.md",
        "docs/portfolio_20261202/ALL_PROJECTS_MEGACHECKLIST.json",
        "docs/portfolio_20261202/SOURCE_MANIFEST.json",
        "docs/portfolio_20261202/VALIDATION.json",
        "docs/OFFICIAL_VIDEO_BENCHMARK_PLAN_20261201.md",
    ]
    for name in state_files:
        add(files, "state/" + name, ROOT / name)

    artifacts = {
        "artifacts/CA_JEPA_Development_Revision_20261201.pdf": ROOT / "output/pdf/CA_JEPA_Development_Revision_20261201.pdf",
        "artifacts/research_package_v2.tar.gz": ROOT / "output/completion_20261201/research_package_v2.tar.gz",
        "artifacts/manuscript_source.tar.gz": ROOT / "output/completion_20261201/manuscript_source.tar.gz",
        "artifacts/release_receipt.json": ROOT / "output/completion_20261201/release_receipt.json",
    }
    for name, source in artifacts.items():
        add(files, name, source)

    for source in sorted(EVIDENCE.rglob("*")):
        if not source.is_file():
            continue
        relative = source.relative_to(EVIDENCE)
        if any(part in EXCLUDED_EVIDENCE_DIRS for part in relative.parts):
            continue
        if source.name in EXCLUDED_EVIDENCE_FILES:
            continue
        add(files, "evidence/" + relative.as_posix(), source)

    forbidden = [
        name for name in files
        if "/official_sources/" in "/" + name or "/official_sources_attempt02/" in "/" + name
    ]
    if forbidden:
        raise ValueError(f"Recovered third-party source selected: {forbidden[:3]}")

    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "full_framework_complete": False,
        "external_percy_delivery": False,
        "formal_release": False,
        "submission": False,
        "third_party_source_included": False,
        "user_attachment_included": False,
        "scope": "Sanitized local handoff; byte verification is not scientific efficacy or independent custody.",
        "files": [
            {"path": name, "bytes": source.stat().st_size, "sha256": sha256(source)}
            for name, source in sorted(files.items())
        ],
    }
    manifest_bytes = (json.dumps(manifest, indent=2, allow_nan=False) + "\n").encode()

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUTPUT, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, source in sorted(files.items()):
            archive.write(source, name)
        archive.writestr("MANIFEST.json", manifest_bytes)

    with zipfile.ZipFile(OUTPUT) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or len(names) != len(files) + 1:
            raise ValueError("Duplicate or missing archive entries")
        if any("official_sources" in name.split("/") for name in names):
            raise ValueError("Recovered third-party source directory leaked into archive")
        for row in manifest["files"]:
            observed = hashlib.sha256(archive.read(row["path"])).hexdigest()
            if observed != row["sha256"]:
                raise ValueError(f"Archive hash mismatch: {row['path']}")
        if archive.read("MANIFEST.json") != manifest_bytes:
            raise ValueError("Manifest bytes changed in archive")

    receipt = {
        "status": "PASS",
        "archive": str(OUTPUT),
        "bytes": OUTPUT.stat().st_size,
        "sha256": sha256(OUTPUT),
        "archive_entries": len(files) + 1,
        "payload_files_verified": len(files),
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "third_party_source_included": False,
        "user_attachment_included": False,
        "full_framework_complete": False,
        "external_percy_delivery": False,
        "note": "Local sanitized handoff only; not independent custody, release, submission, or scientific confirmation.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
