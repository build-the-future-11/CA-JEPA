"""Training-only feature fits; availability indicators and observation ages stay explicit."""
from dataclasses import dataclass, asdict
import numpy as np
import torch


@dataclass
class Standardizer:
    target_center: float
    target_scale: float
    metadata_center: list
    metadata_scale: list
    fitted_groups: list

    @classmethod
    def fit(cls, batch):
        mask = batch["numerical_mask"].bool()
        observed = batch["numerical"][..., 0][mask].detach().cpu().numpy()
        if not len(observed):
            raise ValueError("Cannot fit numerical scaling without training observations")
        meta = batch["metadata"].detach().cpu().numpy()
        metadata_std=meta.std(0)
        return cls(float(observed.mean()), float(observed.std()) if observed.std()>1e-6 else 1.0,
                   meta.mean(0).tolist(), np.where(metadata_std>1e-6,metadata_std,1.0).tolist(),
                   sorted(set(batch["group_ids"])))

    def transform(self, batch):
        result = dict(batch)
        result["raw_numerical"] = batch["numerical"].clone()
        x = batch["numerical"].clone()
        x[..., 0] = (x[..., 0]-self.target_center)/self.target_scale
        result["numerical"] = x
        m = batch["metadata"]
        result["metadata"] = (m-m.new_tensor(self.metadata_center))/m.new_tensor(self.metadata_scale)
        return result

    def to_dict(self):
        return asdict(self)

