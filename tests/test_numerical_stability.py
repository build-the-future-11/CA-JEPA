from types import SimpleNamespace
import torch
from ca_jepa.losses import protected_score, LossConfig


def test_disabled_mean_score_cannot_overflow_or_poison_meta_gradients():
    # The observed look-ahead scale was 35.49. Its log-normal mean overflows
    # float32, although the NLL and median-based score are perfectly finite.
    mu=torch.tensor([[[-1.,-2.]]],requires_grad=True)
    sigma=torch.tensor([[[35.5,.2]]],requires_grad=True)
    output={'mu':mu,'sigma':sigma,'weights':torch.tensor([[[.4,.6]]]),
            'zero_logit':torch.tensor([[-5.]],requires_grad=True),
            'available':torch.tensor([[True,True]]),'failure':torch.tensor([False])}
    batch={'target':torch.tensor([[.4]]),'target_mask':torch.tensor([[True]]),
           'group_ids':['g'],'specimen_ids':['s'],'field_ids':['f']}
    model=SimpleNamespace(config=SimpleNamespace(outcome_scale=1.,hurdle=True))
    score=protected_score(model,batch,output,LossConfig(outer_mae_weight=0.,point_weight=1.))
    assert torch.isfinite(score)
    first=torch.autograd.grad(score,(mu,sigma),create_graph=True)
    assert all(torch.isfinite(g).all() for g in first)
    second=torch.autograd.grad(sum(g.sum() for g in first),(mu,sigma))
    assert all(torch.isfinite(g).all() for g in second)
