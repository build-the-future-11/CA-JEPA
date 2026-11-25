import pytest
import torch

from ca_jepa.model import CAJEPA, ModelConfig
from ca_jepa.adaptation import adapt_prefix, adapter_modules, reset_adapters
from test_model import make_batch


def test_projection_and_reset():
    model = CAJEPA(ModelConfig.compact())
    for module in adapter_modules(model):
        with torch.no_grad():
            module.adapter_A.fill_(100)
            module.adapter_B.fill_(100)
        module.project_adapter(.02)
        assert (module.adapter_A @ module.adapter_B.T).norm() <= module.weight.norm() * .020001
    reset_adapters(model)
    assert all(torch.count_nonzero(module.adapter_A) == 0 for module in adapter_modules(model))


def test_adaptation_rejects_future_labels_and_resets_each_experiment():
    model = CAJEPA(ModelConfig.compact())
    fit = make_batch(b=1, cutoff=1, future=(2.,))
    check = make_batch(b=1, cutoff=2, future=(3.,))
    with pytest.raises(ValueError, match="observed"):
        adapt_prefix(model, [fit], check, current_cutoff=2)
    original = {name: p.clone() for name, p in model.named_parameters() if "adapter_" not in name}
    receipt = adapt_prefix(model, [fit], check, current_cutoff=3, steps=2)
    assert receipt["steps"] == 2
    assert receipt["max_relative_correction"] <= .020001
    for name, parameter in model.named_parameters():
        if name in original:
            torch.testing.assert_close(parameter, original[name])
    skipped = adapt_prefix(model, [], None, current_cutoff=3)
    assert skipped["skipped"]
    assert all(module.adapter_A.count_nonzero() == 0 for module in adapter_modules(model))


def test_adaptation_check_is_reserved_and_steps_are_bounded():
    model = CAJEPA(ModelConfig.compact())
    fit = make_batch(b=1, cutoff=1, future=(2.5,))
    check = make_batch(b=1, cutoff=2, future=(3.,))
    with pytest.raises(ValueError, match="overlaps"):
        adapt_prefix(model, [fit], check, current_cutoff=3)
    with pytest.raises(ValueError, match="five"):
        adapt_prefix(model, [fit], check, current_cutoff=3, steps=6)
