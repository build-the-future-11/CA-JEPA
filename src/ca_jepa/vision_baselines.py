"""A supervised convolutional recurrent comparator with causal image inputs."""
import torch
from torch import nn
from torch.nn import functional as F


class ConvLSTMForecaster(nn.Module):
    def __init__(self, metadata_dim=3, width=16, hurdle=True):
        super().__init__()
        self.hurdle = hurdle
        self.width = width
        self.encoder = nn.Sequential(nn.Conv2d(1, width, 5, 2, 2), nn.GELU(),
                                     nn.Conv2d(width, width, 3, 2, 1), nn.GELU())
        self.cell = nn.Conv2d(2*width, 4*width, 3, padding=1)
        self.head = nn.Sequential(nn.Linear(width+metadata_dim+1, 32), nn.GELU(), nn.Linear(32, 3))

    def forward(self, batch):
        images, mask = batch["images"], batch["image_mask"]
        times, cutoff, future = batch["times"], batch["cutoff"], batch["future_times"]
        if ((times > cutoff[:,None]) & mask).any() or (future <= cutoff[:,None]).any():
            raise ValueError("Future observations violate prefix cutoff")
        feature = self.encoder((images*mask[...,None,None,None]).flatten(0,1))
        feature = feature.reshape(*images.shape[:2], *feature.shape[1:])
        state = torch.zeros_like(feature[:,0]); memory = torch.zeros_like(state)
        for k in range(images.shape[1]):
            gates = self.cell(torch.cat([feature[:,k],state],1))
            input_gate, forget_gate, output_gate, proposal = gates.chunk(4,1)
            new_memory = forget_gate.sigmoid()*memory + input_gate.sigmoid()*proposal.tanh()
            new_state = output_gate.sigmoid()*new_memory.tanh()
            observed = mask[:,k,None,None,None]
            state, memory = torch.where(observed,new_state,state), torch.where(observed,new_memory,memory)
        pooled = state.mean((-2,-1)); horizon = torch.log1p(future-cutoff[:,None])
        predicted = self.head(torch.cat([pooled[:,None].expand(-1,future.shape[1],-1),
                                       batch["metadata"][:,None].expand(-1,future.shape[1],-1),horizon[...,None]],-1))
        available = mask.any(1)
        return {"mu":predicted[...,:1], "sigma":.01+F.softplus(predicted[...,1:2]),
                "weights":torch.ones_like(predicted[...,:1])*available[:,None,None],
                "zero_logit":predicted[...,2], "failure":~available,
                "available":available[:,None], "embeddings":feature.mean((-2,-1)),
                "disagreement":torch.zeros_like(horizon)}
