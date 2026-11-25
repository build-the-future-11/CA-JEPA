#!/usr/bin/env python3
"""Package audited research artifacts, then verify every archived byte digest."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import zipfile
import argparse

root = Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--output',default='output/CA_JEPA_Research_Repository_v4.zip');parser.add_argument('--pdf',default='output/pdf/CA_JEPA_Revised_v4.pdf');parser.add_argument('--receipt',default='output/package_receipt_v4.json');args=parser.parse_args()
destination = root / args.output
temporary = destination.with_suffix(".zip.tmp")


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


audit_path = root / "output/integrity_audit.json"
audit_bytes = audit_path.read_bytes()
audit_digest = hashlib.sha256(audit_bytes).hexdigest()
audit = json.loads(audit_bytes)
if audit.get("status") != "passed" or not audit.get("execution_complete"):
    raise RuntimeError("Packaging requires a passing final audit and no unattempted runs")
inventory = audit.get("verified_artifact_inventory", [])
if not inventory:
    raise RuntimeError("The final audit must bind an explicit artifact inventory")
inventory_paths = set()
for item in inventory:
    path = root / item["path"]
    if item["path"] in inventory_paths:
        raise RuntimeError("Duplicate audited path: " + item["path"])
    inventory_paths.add(item["path"])
    if not path.is_file() or path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
        raise RuntimeError("Audit is stale for " + item["path"])
canonical_pdf = root / args.pdf
if not canonical_pdf.is_file() or str(canonical_pdf.relative_to(root)) not in inventory_paths:
    raise RuntimeError("The canonical final PDF must exist and be included in the final audit")

included = []
folders = ["src", "scripts", "tests", "configs", "docs", "manuscript", "protocols", "results", "reference", "experiments", "data_registry", "research_state", ".github"]
for folder in folders:
    for path in (root / folder).rglob("*"):
        if not path.is_file() or any(p in {"__pycache__", ".pytest_cache"} for p in path.parts):
            continue
        if path.suffix in {".pyc", ".aux", ".blg", ".bcf"} or path.name.endswith(".run.xml"):
            continue
        if folder == "manuscript" and path.suffix in {".pdf", ".log"}:
            continue
        included.append(path)
for name in ["README.md", "pyproject.toml", "requirements-tested.txt", "uv.lock", "Makefile", ".gitignore"]:
    included.append(root / name)
included.extend([audit_path, canonical_pdf])
included.append(root/'output/pdf/CA_JEPA_Revised.pdf')
included.append(root/'output/pdf/CA_JEPA_Revised_v2.pdf')
included.append(root/'output/pdf/CA_JEPA_Revised_v3.pdf')
included.append(root/'output/pdf/main.log')
for folder in [*(root / 'data/public').glob('processed_index*'), root / "output/figures"]:
    included.extend(p for p in folder.rglob("*") if p.is_file())
source = root / "data/public/source"
included.extend(p for p in source.iterdir() if p.is_file() and p.suffix in {".json", ".log"})
included = sorted(set(included))
manifest = {
    "created_at_utc": datetime.now(timezone.utc).isoformat(),
    "audit_sha256": audit_digest,
    "files": [{"path": str(p.relative_to(root)), "bytes": p.stat().st_size, "sha256": digest(p)} for p in included],
    "excluded": "Virtual environment, Git metadata, raw ~3.18 GB source archives and duplicate rechecks, transient render/build caches. Scientific execution and acquisition logs are included.",
    "claim_boundary": "Executed development research, not biomaterial confirmation; failed and invalidated trials remain preserved.",
}
members = {item["path"]: item for item in manifest["files"]}
for item in inventory:
    if members.get(item["path"]) != item:
        raise RuntimeError("Package manifest differs from the audited inventory: " + item["path"])
if members[str(audit_path.relative_to(root))]["sha256"] != audit_digest:
    raise RuntimeError("Audit changed while the package manifest was constructed")
destination.parent.mkdir(parents=True, exist_ok=True)
prefix = "ca-jepa-research/"
with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
    archive.writestr(prefix + "CONTENTS.json", json.dumps(manifest, indent=2) + "\n")
    for path in included:
        archive.write(path, prefix + str(path.relative_to(root)))
with zipfile.ZipFile(temporary) as archive:
    expected = {prefix + item["path"] for item in manifest["files"]} | {prefix + "CONTENTS.json"}
    if set(archive.namelist()) != expected:
        raise RuntimeError("Archive member inventory differs from CONTENTS")
    for item in manifest["files"]:
        h = hashlib.sha256()
        count = 0
        with archive.open(prefix + item["path"]) as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                count += len(chunk)
                h.update(chunk)
        if count != item["bytes"] or h.hexdigest() != item["sha256"]:
            raise RuntimeError("Archived bytes changed during packaging: " + item["path"])
    # Reading every member above also verifies its ZIP CRC.
temporary.replace(destination)
receipt = {
    "file": str(destination), "bytes": destination.stat().st_size, "sha256": digest(destination),
    "file_count": len(included), "crc_verified": True, "all_manifest_sha256_verified": True,
    "audit_sha256": manifest["audit_sha256"], "created_at_utc": manifest["created_at_utc"],
}
(root / args.receipt).write_text(json.dumps(receipt, indent=2) + "\n")
print(json.dumps(receipt))
