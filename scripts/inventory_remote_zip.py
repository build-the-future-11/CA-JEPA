#!/usr/bin/env python3
"""Range-read a public ZIP directory and small metadata without full extraction.

This is preliminary metadata evidence; it never claims full archive integrity.
Every fetched byte range is cached and hashed. The complete source MD5 must
still pass before image ingestion.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile

from download_verified_range import fetch_range


class RangeReader(io.RawIOBase):
    def __init__(self, url, size, cache, maximum=64*1024*1024):
        self.url, self.size, self.cache, self.maximum = url, size, cache, maximum
        self.position, self.downloaded, self.receipts = 0, 0, []
        cache.mkdir(parents=True, exist_ok=True)

    def seekable(self):return True
    def readable(self):return True
    def tell(self):return self.position
    def seek(self, offset, whence=0):
        self.position = offset if whence == 0 else self.position+offset if whence == 1 else self.size+offset
        if self.position < 0:raise ValueError("Negative seek")
        return self.position

    def read(self, size=-1):
        size = self.size-self.position if size < 0 else min(size, self.size-self.position)
        if size <= 0:return b""
        start, end = self.position, self.position+size-1
        file = self.cache/f"{start}_{end}.bin"
        if file.exists():payload = file.read_bytes()
        else:
            if self.downloaded+size > self.maximum:raise ValueError("Metadata range budget exceeded")
            payload = fetch_range(self.url, start, end, self.size, 3, 45)
            file.write_bytes(payload); self.downloaded += len(payload)
        self.receipts.append({"start": start, "end": end, "sha256": hashlib.sha256(payload).hexdigest()})
        self.position += len(payload)
        return payload


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("url");parser.add_argument("--size", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args();args.output.mkdir(parents=True, exist_ok=True)
    reader = RangeReader(args.url, args.size, args.output/"ranges")
    files, documents = [], []
    with zipfile.ZipFile(reader) as archive:
        for item in archive.infolist():
            files.append({"path": item.filename, "bytes": item.file_size, "compressed_bytes": item.compress_size})
            suffix = Path(item.filename).suffix.lower()
            if not item.is_dir() and suffix in {".csv", ".txt", ".md", ".json", ".xml", ".xlsx", ".pdf"} and item.file_size < 2*1024*1024:
                payload = archive.read(item)
                destination = args.output/(hashlib.sha256(item.filename.encode()).hexdigest()[:12]+"_"+Path(item.filename).name)
                destination.write_bytes(payload)
                documents.append({"archive_path": item.filename, "local_path": str(destination), "sha256": hashlib.sha256(payload).hexdigest()})
    (args.output/"inventory.json").write_text(json.dumps({"status": "partial_range_inventory_not_full_integrity", "files": files,
        "metadata_documents": documents, "range_receipts": reader.receipts, "downloaded_bytes": reader.downloaded}, indent=2))
    print(json.dumps({"files": len(files), "documents": documents, "downloaded_bytes": reader.downloaded}, indent=2))


if __name__ == "__main__":main()
