#!/usr/bin/env python3
"""Fetch immutable public Zaritsky archives; retain sizes, hashes, URLs and failures.

Downloads only published GigaDB files. Metadata is refreshed explicitly with
--refresh-metadata. Downloads are atomic and resumable by skipping verified sizes.
"""
from pathlib import Path
import argparse, concurrent.futures, hashlib, json, os, shutil, time, urllib.request, fcntl
API="https://gigadb.org/gigadb/api/dataset/list_dataset_files/?dataset_id=100118&per_page=100"


def download(record,root):
    # Serialize a destination across workers/processes. Different files still
    # download concurrently. A unique temp file cannot be clobbered by another
    # worker even after an interrupted invocation.
    lock_path=root/(record["file_name"]+".lock")
    with lock_path.open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        return _download_locked(record,root)


def _download_locked(record,root):
    dest=root/record["file_name"]; expected=record["file_size"]
    info={"file":record["file_name"],"url":record["url"],"expected_bytes":expected,"condition":record["sample_id"]}
    try:
        if not dest.exists() or dest.stat().st_size!=expected:
            temp=dest.with_suffix(dest.suffix+f".{os.getpid()}.partial")
            with urllib.request.urlopen(record["url"],timeout=120) as response, temp.open("wb") as f:
                shutil.copyfileobj(response,f,1<<20)
            if temp.stat().st_size!=expected: raise ValueError("File size does not match GigaDB metadata")
            temp.replace(dest)
        digest=hashlib.sha256()
        with dest.open("rb") as f:
            for block in iter(lambda:f.read(1<<20),b""): digest.update(block)
        info.update(status="downloaded",bytes=dest.stat().st_size,sha256=digest.hexdigest())
    except Exception as error: info.update(status="failed",error=str(error))
    print(json.dumps(info),flush=True)
    return info


def main():
    p=argparse.ArgumentParser();p.add_argument("--root",default="data/public/source");p.add_argument("--workers",type=int,default=3);p.add_argument("--limit",type=int);p.add_argument("--refresh-metadata",action="store_true");args=p.parse_args()
    root=Path(args.root);root.mkdir(parents=True,exist_ok=True); metadata=root/"gigadb_files.json"
    if args.refresh_metadata or not metadata.exists():
        with urllib.request.urlopen(API,timeout=60) as response: metadata.write_bytes(response.read())
    records=json.loads(metadata.read_text())["data"]["data"]
    selected=sorted((r for r in records if r["file_name"].endswith(".tar.gz")),key=lambda r:r["file_name"])
    if args.limit: selected=selected[:args.limit]
    needed=sum(r["file_size"] for r in selected if not (root/r["file_name"]).exists())
    if shutil.disk_usage(root).free<needed+2_000_000_000: raise RuntimeError("Insufficient free disk for archives and conversion")
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(3,max(1,args.workers))) as pool: receipts=list(pool.map(lambda r:download(r,root),selected))
    manifest={"dataset_doi":"10.5524/100118","metadata_url":API,"retrieved_at_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"files":receipts,"status":"complete" if all(r["status"]=="downloaded" for r in receipts) and len(receipts)==31 else "incomplete"}
    (root/"download_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    if any(r["status"]!="downloaded" for r in receipts): raise SystemExit(1)
if __name__=="__main__": main()
