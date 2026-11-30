#!/usr/bin/env python3
"""Preflight, freeze, or evaluate a custodian-separated confirmation cohort."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from ca_jepa.confirmation import evaluate_once, freeze_protocol, preflight_confirmation


def _add_public_inputs(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--specification", type=Path, required=True)
    parser.add_argument("--artifact", type=Path, action="append", required=True)


def _load(path: Path) -> dict:
    return json.loads(path.read_text())


def _write_new(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    preflight = commands.add_parser("preflight", help="validate public inputs without reading outcomes")
    _add_public_inputs(preflight)
    preflight.add_argument("--report", type=Path, required=True)

    freeze = commands.add_parser("freeze", help="immutably freeze a preflighted protocol")
    _add_public_inputs(freeze)
    freeze.add_argument("--protocol", type=Path, required=True)

    evaluate = commands.add_parser("evaluate", help="consume sealed outcomes exactly once")
    evaluate.add_argument("--protocol", type=Path, required=True)
    evaluate.add_argument("--protocol-sha256", required=True)
    evaluate.add_argument("--outcomes", type=Path, required=True)
    evaluate.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    try:
        if args.command == "preflight":
            result = preflight_confirmation(_load(args.specification), args.artifact)
            _write_new(args.report, result)
            print(json.dumps(result, indent=2, sort_keys=True))
        elif args.command == "freeze":
            digest = freeze_protocol(args.protocol, _load(args.specification), args.artifact)
            print(digest)
        else:
            result = evaluate_once(args.protocol, args.protocol_sha256, args.outcomes, args.output)
            print(json.dumps(result, indent=2, sort_keys=True))
    except (FileExistsError, FileNotFoundError, ValueError, json.JSONDecodeError) as error:
        parser.exit(2, f"confirmation_runner: error: {error}\n")


if __name__ == "__main__":
    main()
