import copy
import pytest
import torch
from ca_jepa.data import make_synthetic,split_groups
from ca_jepa.training import (
    configure_encoder_trainability,
    move_batch,
    resolve_device,
    seed_all,
    shuffle_metadata_rows,
    train_run,
)
from ca_jepa.model import CAJEPA, ModelConfig


def test_device_resolution_and_batch_move_fail_closed(monkeypatch):
    batch={"x":torch.ones(2),"ids":["a","b"]}
    moved=move_batch(batch,"cpu")
    assert moved["x"].device.type=="cpu" and moved["ids"]==batch["ids"]
    assert resolve_device("cpu").type=="cpu"
    monkeypatch.setattr(torch.cuda,"is_available",lambda:False)
    with pytest.raises(RuntimeError,match="CUDA"):
        resolve_device("cuda")


def test_last_two_encoder_stages_are_the_only_unfrozen_stages():
    model=CAJEPA(ModelConfig(metadata_dim=3,context_dim=1,stem_stride=4))
    configure_encoder_trainability(model,"last_two_stages",model.config.blocks_per_stage)
    blocks=[module for module in model.encoder.body if module.__class__.__name__=="ResidualBlock"]
    assert len(blocks)==8
    assert not any(parameter.requires_grad for block in blocks[:4] for parameter in block.parameters())
    assert all(parameter.requires_grad for block in blocks[4:] for parameter in block.parameters())
    projection=[module for module in model.encoder.body if isinstance(module,torch.nn.Linear)]
    assert len(projection)==1 and all(parameter.requires_grad for parameter in projection[0].parameters())


def test_metadata_shuffle_preserves_rows_and_nonshuffle_model_initialization():
    metadata=torch.arange(63,dtype=torch.float32).reshape(21,3)
    for seed in (11,23,37,51,71):
        seed_all(seed)
        expected=metadata[torch.randperm(len(metadata))]
        seed_all(seed)
        rng_before=torch.get_rng_state().clone()
        actual=shuffle_metadata_rows(metadata,seed)
        assert torch.equal(actual,expected)
        assert torch.equal(torch.get_rng_state(),rng_before)
        shuffled_initialization=CAJEPA(ModelConfig.compact(metadata_dim=3,context_dim=1)).state_dict()
        seed_all(seed)
        standard_initialization=CAJEPA(ModelConfig.compact(metadata_dim=3,context_dim=1)).state_dict()
        assert all(torch.equal(value,standard_initialization[name]) for name,value in shuffled_initialization.items())


def test_metadata_shuffle_is_independent_of_unrelated_global_rng_draws():
    metadata=torch.arange(24,dtype=torch.float32).reshape(8,3)
    expected=shuffle_metadata_rows(metadata,11)
    torch.manual_seed(905)
    torch.rand(27)
    before=torch.get_rng_state().clone()
    assert torch.equal(shuffle_metadata_rows(metadata,11),expected)
    assert torch.equal(torch.get_rng_state(),before)


def test_nonfinite_training_gradient_fails_before_update_or_checkpoint(tmp_path,monkeypatch):
    import ca_jepa.training as training
    class InfiniteGradientModel(CAJEPA):
        def __init__(self,*args,**kwargs):
            super().__init__(*args,**kwargs)
            next(self.encoder.parameters()).register_hook(lambda gradient:torch.full_like(gradient,float("inf")))
    monkeypatch.setattr(training,"CAJEPA",InfiniteGradientModel)
    optimizer_steps=[]
    original_step=torch.optim.AdamW.step
    def track_step(self,*args,**kwargs):
        optimizer_steps.append(True)
        return original_step(self,*args,**kwargs)
    monkeypatch.setattr(torch.optim.AdamW,"step",track_step)
    data=make_synthetic(n_groups=20,image_size=8)
    splits=split_groups(data)
    config={"evidence_type":"synthetic_engineering","capacity":"compact","epochs":1,
            "warmup_epochs":1,"steps_per_epoch":1,"batch_size":4,"patience":3,
            "cutoff":2.,"future_times":[5.]}
    with pytest.raises(RuntimeError,match="non-finite"):
        train_run(data,splits,config,"fixed_jepa",11,tmp_path/"bad_gradient")
    assert not optimizer_steps
    assert not (tmp_path/"bad_gradient"/"checkpoint.pt").exists()


def test_test_labels_cannot_change_selected_model(tmp_path):
    torch.set_num_threads(1)
    data=make_synthetic(n_groups=20,image_size=8)
    splits=split_groups(data)
    altered=copy.deepcopy(data)
    for trajectory in altered:
        if trajectory.experiment_id in splits["test"]:
            trajectory.target[trajectory.times>2]*=4
    config={"evidence_type":"synthetic_engineering","capacity":"compact","epochs":2,
            "warmup_epochs":1,"steps_per_epoch":1,"batch_size":4,"patience":3,
            "cutoff":2.,"future_times":[5.,8.,10.],"evaluation_roles":["test"]}
    a=train_run(data,splits,config,"fixed_jepa",11,tmp_path/"a")
    b=train_run(altered,splits,config,"fixed_jepa",11,tmp_path/"b")
    assert a["selected_epoch"]==b["selected_epoch"]
    assert a["selection_mae"]==b["selection_mae"]
    assert set(a["preprocessing"]["fitted_groups"])==set(splits["fit"]+splits["meta"])
    state_a=torch.load(tmp_path/"a"/"checkpoint.pt",weights_only=True)["model_state"]
    state_b=torch.load(tmp_path/"b"/"checkpoint.pt",weights_only=True)["model_state"]
    assert all(torch.equal(state_a[k],state_b[k]) for k in state_a)
    assert a["evaluations"]["test_clean"]["mae"]!=b["evaluations"]["test_clean"]["mae"]
