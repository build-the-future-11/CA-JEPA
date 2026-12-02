"""Small from-scratch neural comparators, not pretrained or published SOTA replicas."""
import torch
from torch import nn


class ShapeConvLSTM(nn.Module):
    """Convolutional input/state LSTM with a horizon-conditioned occupancy head."""
    def __init__(self, width=8):
        super().__init__()
        self.width = width
        self.gates = nn.Conv2d(width + 2, 4 * width, 3, padding=1)
        self.head = nn.Sequential(nn.Conv2d(width + 1, width, 3, padding=1), nn.SiLU(), nn.Conv2d(width, 1, 1))

    def forward(self, masks, numerical):
        state = masks.new_zeros(len(masks), self.width, 8, 8)
        memory = torch.zeros_like(state)
        for t in range(2):
            area = numerical[:, t, None, None, None].expand(-1, 1, 8, 8)
            gates = self.gates(torch.cat([masks[:, t:t + 1], area, state], dim=1))
            i, f, o, proposal = gates.chunk(4, dim=1)
            memory = f.sigmoid() * memory + i.sigmoid() * proposal.tanh()
            state = o.sigmoid() * memory.tanh()
        horizon = torch.log1p(numerical[:, 2, None, None, None]).expand(-1, 1, 8, 8)
        return self.head(torch.cat([state, horizon], dim=1)).sigmoid()[:, 0]


class ShapeTemporalCNN(nn.Module):
    """Compact temporal-channel CNN; not a reproduction of SimVP or SimVPv2."""
    def __init__(self):
        super().__init__()
        self.network = nn.Sequential(nn.Conv2d(5, 16, 3, padding=1), nn.SiLU(),
                                     nn.Conv2d(16, 16, 3, padding=1), nn.SiLU(), nn.Conv2d(16, 1, 1))

    def forward(self, masks, numerical):
        scalars = torch.stack([numerical[:, 0], numerical[:, 1], torch.log1p(numerical[:, 2])], dim=1)
        scalars = scalars[:, :, None, None].expand(-1, -1, 8, 8)
        return self.network(torch.cat([masks, scalars], dim=1)).sigmoid()[:, 0]


class ShapeNumericalMLP(nn.Module):
    def __init__(self):
        super().__init__()
        self.network = nn.Sequential(nn.Linear(5, 32), nn.SiLU(), nn.Linear(32, 64))

    def forward(self, masks, numerical):
        return self.network(numerical).sigmoid().reshape(-1, 8, 8)
