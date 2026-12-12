"""Task-trained spatial image correction with observed-area supervision."""
import torch
from torch import nn


class PixelResidual(nn.Module):
    def __init__(self, numerical_dim, use_images):
        super().__init__()
        self.use_images = use_images
        self.numerical = nn.Sequential(nn.Linear(numerical_dim,32),nn.GELU(),nn.Linear(32,32),nn.GELU())
        if use_images:
            self.encoder = nn.Sequential(
                nn.Conv2d(4,8,5,2,2),nn.GroupNorm(4,8),nn.GELU(),
                nn.Conv2d(8,16,3,2,1),nn.GroupNorm(4,16),nn.GELU(),
                nn.Conv2d(16,32,3,2,1),nn.GroupNorm(4,32),nn.GELU(),
                nn.Conv2d(32,32,3,2,1),nn.GroupNorm(4,32),nn.GELU(),
                nn.AdaptiveAvgPool2d(4),nn.Flatten(),nn.Linear(512,32),nn.GELU())
            self.area_head = nn.Linear(32,1)
        self.head = nn.Sequential(nn.Linear(64 if use_images else 32,32),nn.GELU(),nn.Linear(32,1))
        final = self.head[-1]
        assert isinstance(final, nn.Linear)
        nn.init.zeros_(final.weight)
        nn.init.zeros_(final.bias)

    def forward(self, numerical, pixels, anchor, project=True):
        n = self.numerical(numerical)
        area = None
        if self.use_images:
            v = self.encoder(pixels)
            area = self.area_head(v).squeeze(-1)
            n = torch.cat([n,v],-1)
        raw = anchor+.25*torch.tanh(self.head(n).squeeze(-1))
        point = torch.where(raw >= 0,raw,torch.zeros_like(raw)) if project else raw
        return point, area
