#!/usr/bin/env python3
"""Create a non-inferential file inventory for a directory or ZIP archive."""
from __future__ import annotations

import argparse
import json
import zipfile
from collections import Counter
from pathlib import Path

from ca_jepa.external_data import sha256_file


IMAGE_SUFFIXES = {".bmp", ".czi", ".jpeg", ".jpg", ".nd2", ".ome.tif", ".ome.tiff", ".png", ".tif", ".tiff"}


def suffix(name: str) -> str:
    lower = name.lower()
    for compound in (".ome.tiff", ".ome.tif"):
        if lower.endswith(compound):
            return compound
    return Path(lower).suffix or "[none]"


def inventory_directory(path: Path) -> tuple[list[dict[str, object]], int]:
    rows = []
    total = 0
    for file in sorted(item for item in path.rglob("*") if item.is_file()):
        size = file.stat().st_size
        total += size
        rows.append({"path": file.relative_to(path).as_posix(), "bytes": size})
    return rows, total


def inventory_zip(path: Path) -> tuple[list[dict[str, object]], int]:
    rows = []
    total = 0
    with zipfile.ZipFile(path) as archive:
        for item in sorted((entry for entry in archive.infolist() if not entry.is_dir()), key=lambda entry: entry.filename):
            total += item.file_size
            rows.append({
                "path": item.filename,
                "bytes": item.file_size,
                "compressed_bytes": item.compress_size,
                "crc32": f"{item.CRC:08x}",
            })
    return rows, total


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--dataset-id", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--include-files", action="store_true", help="Include the full file listing in JSON")
    args = parser.parse_args()

    if args.source.is_dir():
        files, uncompressed_bytes = inventory_directory(args.source)
        kind = "directory"
        source_bytes = uncompressed_bytes
        source_sha256 = None
    elif args.source.is_file() and args.source.suffix.lower() == ".zip":
        files, uncompressed_bytes = inventory_zip(args.source)
        kind = "zip"
        source_bytes = args.source.stat().st_size
        source_sha256 = sha256_file(args.source)
    else:
        raise SystemExit("Source must be a directory or ZIP archive")

    suffixes = Counter(suffix(str(row["path"])) for row in files)
    image_files = sum(count for extension, count in suffixes.items() if extension in IMAGE_SUFFIXES)
    top_directories = Counter(Path(str(row["path"])).parts[0] for row in files if Path(str(row["path"])).parts)
    result = {
        "status": "inventory_only",
        "dataset_id": args.dataset_id,
        "source": str(args.source.resolve()),
        "source_kind": kind,
        "source_bytes": source_bytes,
        "source_sha256": source_sha256,
        "file_count": len(files),
        "image_file_count": image_files,
        "uncompressed_bytes": uncompressed_bytes,
        "extensions": dict(sorted(suffixes.items())),
        "top_directories": dict(sorted(top_directories.items())),
        "limitations": [
            "File names do not establish biological independence, treatment, time, or replicate identity.",
            "This inventory is not an admission decision and does not create a training manifest.",
        ],
    }
    if args.include_files:
        result["files"] = files
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: result[key] for key in ("dataset_id", "file_count", "image_file_count", "uncompressed_bytes")}, indent=2))


if __name__ == "__main__":
    main()
