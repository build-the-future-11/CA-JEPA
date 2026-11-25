"""Preflight a full-resolution, batch-four Fourier meta update on fitting roles."""
from pathlib import Path
import json,time,resource,hashlib
import numpy as np
import torch
from ca_jepa.data import Trajectory,make_batch
from ca_jepa.preprocessing import Standardizer
from ca_jepa.model import CAJEPA,ModelConfig
from ca_jepa.losses import LossConfig,loss_bundle
from ca_jepa.meta import meta_step
from ca_jepa.training import seed_all
from ca_jepa.cli import source_digest

root=Path(__file__).resolve().parents[1]
split=json.loads((root/'results/continuation_20261119/splits.json').read_text())
directory=root/'data/public/processed_index_256'
manifest=json.loads((directory/'manifest.json').read_text())
groups=split['fit'][:4]+split['meta'][:4]
trajectories=[]
for record in manifest['records']:
    if record['experiment_id'] not in groups:continue
    path=directory/record['file']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==record['sha256']
    with np.load(path,allow_pickle=False) as a:
        keep=(a['times']<=12)|np.isin(a['times'],[24,36])
        arrays={k:a[k][keep].copy() if k!='metadata' else a[k].copy()
                for k in ('times','images','target','target_mask','image_mask','metadata')}
    trajectories.append(Trajectory(**{k:record[k] for k in ('experiment_id','specimen_id','field_id','condition','source')},**arrays))
seed_all(11,cpu_threads=2)
scaler=Standardizer.fit(make_batch(trajectories,12.,[24.,36.]))
fit=scaler.transform(make_batch([t for t in trajectories if t.experiment_id in split['fit'][:4]],12.,[24.,36.]))
meta=scaler.transform(make_batch([t for t in trajectories if t.experiment_id in split['meta'][:4]],12.,[24.,36.]))
model=CAJEPA(ModelConfig(metadata_dim=3,context_dim=1,residual_prior=True,
    image_encoder_type='fourier_learned',stem_stride=4,encoder_chunk_size=8,time_unit=6.,max_step=6.))
loss=LossConfig(auxiliary_budget=.1,variance_weight=.05,covariance_weight=.005,
                branch_weight=.1,point_weight=1.,outer_mae_weight=0.)
online=torch.optim.AdamW(model.online_parameters(),lr=3e-4)
controller=torch.optim.Adam(model.controller.parameters(),lr=1e-3)
start=time.perf_counter()
# A real update moves the composition away from exact identity before testing
# the second-order look-ahead through FFT, recomposition, and target encoder.
first=loss_bundle(model,fit,config=loss);first['objective'].backward()
torch.nn.utils.clip_grad_norm_(model.online_parameters(),1.,error_if_nonfinite=True);online.step();model.update_target()
online.zero_grad(set_to_none=True)
meta_log=meta_step(model,fit,meta,controller,loss_config=loss)
bundle=loss_bundle(model,fit,config=loss);bundle['objective'].backward()
record={'status':'passed','purpose':'resource and differentiation preflight, not efficacy',
    'source_sha256':source_digest(),'actual_channels':1,'image_size':256,'batch_size':4,
    'prefix_frames':fit['images'].shape[1],'cpu_threads':torch.get_num_threads(),
    'seconds':time.perf_counter()-start,'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    'parameters_total':sum(p.numel() for p in model.parameters()),
    'parameters_online':sum(p.numel() for p in model.online_parameters()),
    'meta':meta_log,'finite_gradients':all(p.grad is None or torch.isfinite(p.grad).all().item() for p in model.parameters())}
assert record['finite_gradients'] and not meta_log['skipped']
out=root/'results/fourier_20261119/resource_probe.json'
out.write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2))
