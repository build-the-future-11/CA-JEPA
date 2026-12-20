import json
import torch
from ca_jepa.losses import outcome_nll

for dtype in (torch.float16, torch.bfloat16, torch.float32, torch.float64):
    for value in (0., 1.):
        mu = torch.zeros(1, 1, 2, dtype=dtype, requires_grad=True)
        sigma = torch.full_like(mu, .01, requires_grad=True)
        zero = torch.zeros(1, 1, dtype=dtype, requires_grad=True)
        output = dict(mu=mu, sigma=sigma, weights=torch.ones_like(mu)/2, zero_logit=zero)
        target = torch.full((1, 1), value, dtype=dtype)
        loss, _ = outcome_nll(output, target)
        first = torch.autograd.grad(loss.sum(), (mu, sigma, zero), create_graph=True)
        second = torch.autograd.grad(sum(g.sum() for g in first), (mu, sigma, zero), allow_unused=True)
        print(json.dumps(dict(dtype=str(dtype), target=value, loss=float(loss.detach()),
              first_finite=all(torch.isfinite(g).all().item() for g in first),
              second_finite=all(g is None or torch.isfinite(g).all().item() for g in second))))
