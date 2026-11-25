#!/usr/bin/env python3
"""Full layer configuration on a small tensor fixture, not a full-scale experiment."""
from pathlib import Path
import argparse
import resource
import time
import torch
from ca_jepa.data import make_synthetic,make_batch
from ca_jepa.model import CAJEPA,ModelConfig
from ca_jepa.losses import loss_bundle
from ca_jepa.training import json_write,seed_all

parser=argparse.ArgumentParser()
parser.add_argument("--image-size",type=int,default=32)
parser.add_argument("--output",default="results/full_architecture_check.json")
args=parser.parse_args()
seed_all(2026)
started=time.perf_counter()
model=CAJEPA(ModelConfig(numerical_dim=4,metadata_dim=3,context_dim=1))
batch=make_batch(make_synthetic(n_groups=2,image_size=args.image_size),cutoff=2,future_times=[5,8])
bundle=loss_bundle(model,batch,weight_mode="fixed")
bundle["objective"].backward()
gradients=[p.grad for p in model.online_parameters() if p.grad is not None]
assert gradients and all(torch.isfinite(g).all() for g in gradients)
assert all(p.grad is None for p in model.target_encoder.parameters())
result={"status":"passed","evidence_type":"full_architecture_small_tensor_engineering_check",
        "groups":2,"image_size":args.image_size,"prefix_frames":3,"horizons":2,
        "parameters_total":sum(p.numel() for p in model.parameters()),
        "parameters_online":sum(p.numel() for p in model.online_parameters()),
        "objective":float(bundle["objective"].detach()),"finite_online_gradients":True,
        "no_target_gradients":True,"elapsed_seconds":time.perf_counter()-started,
        "peak_resident_bytes_macos":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "limitation":"One forward/backward check on a synthetic tensor fixture; not trained scientific efficacy or a complete experiment."}
json_write(args.output,result)
print(result)
