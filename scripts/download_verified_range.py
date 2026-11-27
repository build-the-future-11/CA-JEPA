#!/usr/bin/env python3
"""Download a large public artifact in verified, non-overlapping byte ranges."""
from __future__ import annotations

import argparse
import hashlib
import http.client
import json
import os
import re
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


CONTENT_RANGE = re.compile(r"^bytes (\d+)-(\d+)/(\d+)$")


def digest(path: Path, algorithm: str) -> str:
    result = hashlib.new(algorithm)
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            result.update(chunk)
    return result.hexdigest()


def parse_content_range(value: str) -> tuple[int, int, int]:
    match = CONTENT_RANGE.fullmatch(value.strip())
    if not match:
        raise ValueError(f"Invalid Content-Range: {value!r}")
    return tuple(int(item) for item in match.groups())  # type: ignore[return-value]


def fetch_range(url: str, start: int, end: int, total: int, attempts: int, timeout: int) -> bytes:
    expected = end - start + 1
    received = bytearray()
    for attempt in range(1, attempts + 1):
        next_start = start + len(received)
        request = urllib.request.Request(url, headers={"Range": f"bytes={next_start}-{end}", "User-Agent": "ca-jepa-dataset-audit/1.0"})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                observed = parse_content_range(response.headers.get("Content-Range", ""))
                if observed != (next_start, end, total):
                    raise RuntimeError(f"Unexpected range: requested {(next_start, end, total)}, received {observed}")
                try:payload = response.read()
                except http.client.IncompleteRead as error:payload = error.partial
                if not 0 < len(payload) <= expected-len(received):raise RuntimeError("Invalid range payload length")
                # Header-verified bytes from an interrupted body are a prefix of
                # this range. Request only the remainder; the final archive
                # digest still has to match the publisher before admission.
                received.extend(payload)
                if len(received) == expected:return bytes(received)
                raise RuntimeError("Interrupted range prefix retained; requesting remainder")
        except urllib.error.HTTPError as error:
            if error.code in {401,403,404,410,416}:
                raise RuntimeError(f"HTTP {error.code}; request requires access or source correction") from error
            if attempt == attempts:raise RuntimeError(f"HTTP {error.code}; retry budget exhausted") from error
            if error.code == 429:
                delay=float(error.headers.get('Retry-After','60'))
                if not 0 <= delay <= 300:raise RuntimeError('Server requests a longer pause; resume later') from error
                time.sleep(delay)
            else:time.sleep(min(2**attempt,30))
        except (OSError, RuntimeError, urllib.error.URLError, http.client.IncompleteRead) as error:
            if attempt == attempts:
                raise RuntimeError(f"Range {start}-{end} failed after {attempts} attempts") from error
            time.sleep(min(2**attempt, 10))
    raise AssertionError("unreachable")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("output", type=Path)
    parser.add_argument("--expected-bytes", type=int, required=True)
    parser.add_argument("--expected-md5")
    parser.add_argument("--expected-sha256")
    parser.add_argument("--chunk-bytes", type=int, default=8 * 1024 * 1024)
    parser.add_argument("--attempts", type=int, default=4)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--timeout-seconds", type=int, default=300)
    args = parser.parse_args()
    if args.expected_bytes <= 0 or args.chunk_bytes <= 0 or args.workers <= 0 or args.timeout_seconds <= 0:
        raise SystemExit("Expected size, chunk size, workers and timeout must be positive")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    partial = args.output.with_name(args.output.name + ".part")
    if args.output.exists():
        checks = {
            "bytes": args.output.stat().st_size == args.expected_bytes,
            "md5": not args.expected_md5 or digest(args.output, "md5") == args.expected_md5.lower(),
            "sha256": not args.expected_sha256 or digest(args.output, "sha256") == args.expected_sha256.lower(),
        }
        if all(checks.values()):
            print(json.dumps({"status": "already_verified", "output": str(args.output), **checks}, indent=2))
            return
        raise SystemExit(f"Existing output failed verification; preserve or move it before retrying: {checks}")

    offset = partial.stat().st_size if partial.exists() else 0
    if offset > args.expected_bytes:
        raise SystemExit(f"Partial file is larger than expected: {offset} > {args.expected_bytes}")

    with partial.open("ab") as handle:
        while offset < args.expected_bytes:
            ranges=[]
            batch_offset=offset
            for _ in range(args.workers):
                if batch_offset >= args.expected_bytes:
                    break
                end=min(batch_offset+args.chunk_bytes,args.expected_bytes)-1
                ranges.append((batch_offset,end))
                batch_offset=end+1
            with ThreadPoolExecutor(max_workers=args.workers) as executor:
                payloads=list(executor.map(
                    lambda bounds: fetch_range(
                        args.url,bounds[0],bounds[1],args.expected_bytes,args.attempts,args.timeout_seconds
                    ),
                    ranges,
                ))
            for payload in payloads:
                handle.write(payload)
                offset += len(payload)
                print(json.dumps({"downloaded": offset, "expected": args.expected_bytes}),flush=True)
            handle.flush()
            os.fsync(handle.fileno())

    checks = {
        "bytes": partial.stat().st_size == args.expected_bytes,
        "md5": not args.expected_md5 or digest(partial, "md5") == args.expected_md5.lower(),
        "sha256": not args.expected_sha256 or digest(partial, "sha256") == args.expected_sha256.lower(),
    }
    if not all(checks.values()):
        raise SystemExit(f"Completed transfer failed verification; partial retained: {checks}")
    partial.replace(args.output)
    print(json.dumps({"status": "verified", "output": str(args.output.resolve()), **checks}, indent=2))


if __name__ == "__main__":
    main()
