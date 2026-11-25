#!/usr/bin/env python3
"""One synthetic 256-pixel numerical resource probe; not an efficacy result."""
import json,resource,time
from pathlib import Path
import torch
from ca_jepa.data import make_synthetic,make_batch
from ca_jepa.model import ModelConfig,CAJEPA
from ca_jepa.losses import loss_bundle
from ca_jepa.meta import meta_step
from ca_jepa.training import seed_all
seed_all(11);torch.set_num_threads(2)
data=make_synthetic(n_groups=4,n_frames=16,image_size=256)
fit=make_batch(data[:2],8.,[9.,10.]);meta=make_batch(data[2:],8.,[9.,10.])
model=CAJEPA(ModelConfig(metadata_dim=3,context_dim=1))
optimizer=torch.optim.Adam(model.controller.parameters(),lr=1e-4)
start=time.perf_counter();log=meta_step(model,fit,meta,optimizer)
model.zero_grad();loss=loss_bundle(model,fit);loss['objective'].backward()
r={'evidence_type':'synthetic_resource_probe','image_size':256,'prefix_frames':fit['images'].shape[1],'batch_size':2,'cpu_threads':2,'seconds_meta_plus_backward':time.perf_counter()-start,'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'finite_gradients':all(torch.isfinite(p.grad).all().item() for p in model.online_parameters() if p.grad is not None),'meta':log}
Path('results/continuation_20261119').mkdir(exist_ok=True)
Path('results/continuation_20261119/full256_resource_probe.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r),flush=True)
