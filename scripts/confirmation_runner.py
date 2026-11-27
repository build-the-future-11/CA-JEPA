#!/usr/bin/env python3
"""Freeze or evaluate a biologically admitted, custodian-separated cohort."""
import argparse
import json
from pathlib import Path

from ca_jepa.confirmation import evaluate_once, freeze_protocol


def main():
    parser=argparse.ArgumentParser();commands=parser.add_subparsers(dest='command',required=True)
    freeze=commands.add_parser('freeze');freeze.add_argument('--specification',type=Path,required=True)
    freeze.add_argument('--artifact',type=Path,action='append',required=True);freeze.add_argument('--protocol',type=Path,required=True)
    evaluate=commands.add_parser('evaluate');evaluate.add_argument('--protocol',type=Path,required=True)
    evaluate.add_argument('--protocol-sha256',required=True);evaluate.add_argument('--outcomes',type=Path,required=True)
    evaluate.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.command=='freeze':
        print(freeze_protocol(args.protocol,json.loads(args.specification.read_text()),args.artifact))
    else:print(json.dumps(evaluate_once(args.protocol,args.protocol_sha256,args.outcomes,args.output),indent=2))


if __name__=='__main__':main()
