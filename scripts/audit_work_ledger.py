#!/usr/bin/env python3
"""Audit a project work ledger and save an immutable snapshot of its evidence."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from ca_jepa.work_ledger import audit_ledger


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = args.ledger.read_bytes()
    report = audit_ledger(json.loads(raw), args.root)
    report.update(checked_at=datetime.now(timezone.utc).isoformat(),
                  ledger_sha256=hashlib.sha256(raw).hexdigest())
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "counts", "errors", "warnings")}))
    return 0 if report["status"] == "passed" else 2


if __name__ == "__main__":
    raise SystemExit(main())
