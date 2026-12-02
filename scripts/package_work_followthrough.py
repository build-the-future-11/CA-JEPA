#!/usr/bin/env python3
"""Package current source and the bounded follow-through evidence for local review."""
import argparse
import json
import shutil
import tarfile
from pathlib import Path

from ca_jepa.bound_hybrid import digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    archive = args.output.with_suffix(".tar.gz")
    if archive.exists():
        raise FileExistsError(archive)
    args.output.mkdir(parents=True, exist_ok=False)
    folders = ["src", "scripts", "tests", "schemas", "configs", "protocols",
               "results/baseline_challenge_cache_20261201", "results/boundary_hybrid_20261201",
               "results/future_shape_candidate_20261127"]
    files = [Path(name) for name in ("pyproject.toml", "requirements-preprint.lock", "requirements-preprint.in")]
    files.extend(Path("docs").glob("*.md"))
    files.extend(Path("docs").glob("PROJECT_MEGACHECKLIST*.json"))
    for folder in folders:
        files.extend(path for path in Path(folder).rglob("*") if path.is_file()
                     and "__pycache__" not in path.parts and path.suffix != ".pyc")
    results = Path("results/remaining_work_execution_20261201")
    files.extend(path for path in results.rglob("*") if path.is_file()
                 and "official_sources" not in path.parts and path.suffix in {".json", ".log", ".npz", ".npy"})
    for source in sorted(set(files)):
        destination = args.output / source
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    (args.output / "REPRODUCE.md").write_text("""# Local follow-through source and replay package

Use Python 3.11 with the hash-locked requirements-preprint.lock environment.
From this package root, set PYTHONPATH=src, OPENBLAS_NUM_THREADS=1 and
OMP_NUM_THREADS=1. Run `python -m pytest -q`.
Run `python scripts/verify_bound_hybrid.py --output results/new_replay`.
Run `python scripts/prepare_official_video_benchmark.py --output results/new_adapter`.

The manifest binds every included file. This package includes the prefix cache
and frozen numerical model needed for those two commands. Other historical
scripts may require artifacts outside this small package. The full historical
experiment suite, raw-image archives, email correspondence, protected data,
third-party official sources, and a completed official-model training environment
are not included. Rooted documentation links to other studies describe project
provenance and do not claim those complete studies are bundled here.

The official-source receipt records verified upstream revisions and URLs; it
does not grant a redistribution license. This is a local author-review artifact,
not a public release, independent-host reproduction or independent confirmation.
""")
    manifest = {str(path.relative_to(args.output)): digest(path)
                for path in sorted(args.output.rglob("*")) if path.is_file()}
    (args.output / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")
    with tarfile.open(archive, "x:gz") as bundle:
        for path in sorted(args.output.rglob("*")):
            if path.is_file():
                bundle.add(path, arcname=str(path.relative_to(args.output)), recursive=False)
    receipt = {"status": "local_package_built_restore_pending", "archive": str(archive),
               "sha256": digest(archive), "files": len(manifest), "bytes": archive.stat().st_size,
               "public_release": False, "independent_backup": False}
    args.output.with_suffix(".receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
