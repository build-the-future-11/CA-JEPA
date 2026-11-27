#!/usr/bin/env python3
"""Record runtime provenance and boundary gradients without altering packages."""
import argparse
import base64
import hashlib
import importlib.metadata as metadata
import json
import platform
import sys
from pathlib import Path

import torch


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    distribution=metadata.distribution('torch')
    checked=0
    mismatches=[]
    for item in distribution.files:
        if item.hash is None:
            continue
        path=distribution.locate_file(item)
        if not path.is_file():
            mismatches.append(str(item))
            continue
        with path.open('rb') as f:
            observed=base64.urlsafe_b64encode(hashlib.file_digest(f,item.hash.mode).digest()).decode().rstrip('=')
        checked+=1
        if observed!=item.hash.value:
            mismatches.append(str(item))
    gradient={}
    for name,function in [('clamp_min',lambda x:x.clamp_min(0)),('where',lambda x:torch.where(x>=0,x,torch.zeros_like(x))),('unprojected',lambda x:x)]:
        x=torch.tensor([0.],requires_grad=True)
        function(x).sum().backward()
        gradient[name]=float(x.grad.item())
    result={'python':sys.version,'executable':sys.executable,'platform':platform.platform(),
            'torch_path':torch.__file__,'torch_git':torch.version.git_version,
            'packages':{d.metadata['Name']:d.version for d in metadata.distributions()},
            'torch_record_files_checked':checked,'torch_record_mismatches':mismatches,
            'zero_boundary_derivatives':gradient,
            'scope':'Installed RECORD integrity, not proof of scientific validity. Clean install additionally uses the PyPI hash lock.'}
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='packages'}))
    assert not mismatches


if __name__=='__main__':
    main()
