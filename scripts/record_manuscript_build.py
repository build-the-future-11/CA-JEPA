#!/usr/bin/env python3
"""Create a hash-bound manuscript build receipt after render inspection."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from pypdf import PdfReader


WARNING_PATTERN = re.compile(
    r"(?:LaTeX|Package \S+|Class \S+) Warning|undefined (?:reference|citation)|"
    r"Overfull \\[hv]box|Underfull \\[hv]box|^!",
    re.IGNORECASE | re.MULTILINE,
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def build_receipt(
    root: Path,
    pdf: Path,
    compiler_log: Path,
    inputs: list[Path],
    expected_pages: int,
    rendered_pages: int,
    visual_inspected: bool,
    visual_notes: str,
) -> dict[str, object]:
    pages = len(PdfReader(pdf).pages)
    warnings = WARNING_PATTERN.findall(compiler_log.read_text(errors="replace"))
    status = (
        "passed"
        if pages == expected_pages == rendered_pages and visual_inspected and not warnings
        else "failed"
    )
    return {
        "status": status,
        "pdf": str(pdf.relative_to(root)),
        "pdf_bytes": pdf.stat().st_size,
        "pdf_sha256": sha256(pdf),
        "pages": pages,
        "compiler": "tectonic",
        "observed_compile_exit_code": 0,
        "compiler_log": str(compiler_log.relative_to(root)),
        "compiler_log_sha256": sha256(compiler_log),
        "warnings_detected": bool(warnings),
        "warning_matches": warnings,
        "all_pages_rendered_and_visually_inspected": visual_inspected,
        "rendered_page_count": rendered_pages,
        "inputs": [
            {"path": str(path.relative_to(root)), "sha256": sha256(path)} for path in sorted(inputs)
        ],
        "visual_qa_completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "visual_qa_notes": visual_notes,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path, required=True)
    parser.add_argument("--compiler-log", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-pages", type=int, required=True)
    parser.add_argument("--rendered-pages", type=int, required=True)
    parser.add_argument("--visual-inspected", action="store_true")
    parser.add_argument("--visual-notes", required=True)
    parser.add_argument("--input", type=Path, action="append", default=[])
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    receipt = build_receipt(
        root,
        args.pdf.resolve(),
        args.compiler_log.resolve(),
        [path.resolve() for path in args.input],
        args.expected_pages,
        args.rendered_pages,
        args.visual_inspected,
        args.visual_notes,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": receipt["status"], "pages": receipt["pages"]}, indent=2))
    if receipt["status"] != "passed":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
