"""Experimental channel-by-frequency decomposition; no biological layer claims.

Inputs are registered, measured channels. Frequency is in cycles/pixel, NOT nm.
This module has no future-frame input. The integrated wrapper retains the full
CA-JEPA image backbone and begins at its original mapping.
"""
import math
import torch
from torch import nn
from torch.nn import functional as F


def _gaussian_blur(images, sigma):
    radius = math.ceil(3 * sigma)
    if min(images.shape[-2:]) <= radius:
        raise ValueError('Spatial-control images must exceed the Gaussian radius')
    coordinates = torch.arange(-radius, radius + 1, device=images.device, dtype=images.dtype)
    kernel = torch.exp(-0.5 * (coordinates / sigma).square())
    kernel = kernel / kernel.sum()
    channels = images.shape[1]
    horizontal = kernel.reshape(1, 1, 1, -1).expand(channels, 1, 1, -1)
    vertical = kernel.reshape(1, 1, -1, 1).expand(channels, 1, -1, 1)
    padded = F.pad(images, (radius, radius, radius, radius), mode='reflect')
    blurred = F.conv2d(padded, horizontal, groups=channels)
    return F.conv2d(blurred, vertical, groups=channels)


def spatial_filter_bands(images, sigmas=(1.0, 3.0)):
    """Fixed Gaussian/Laplacian-style partition that sums exactly to input."""
    if len(sigmas) != 2 or not all(math.isfinite(value) and value > 0 for value in sigmas):
        raise ValueError('Exactly two positive finite spatial sigmas are required')
    if sigmas[0] >= sigmas[1]:
        raise ValueError('Spatial sigmas must be strictly ordered')
    fine = _gaussian_blur(images, sigmas[0])
    coarse = _gaussian_blur(images, sigmas[1])
    return torch.stack((coarse, fine - coarse, images - fine), dim=1)


class FourierBands(nn.Module):
    """Smooth radial partition of unity, retaining complex Fourier phase.

    Bands overlap and are not orthogonal: their energies need not sum to input
    energy. Their signed spatial reconstructions do sum to the input. Reflection
    padding mitigates, but does not eliminate, periodic boundary artifacts.
    """

    def __init__(self, cutoffs=(0.06, 0.18), temperature=0.015, padding=8,
                 learnable=True):
        super().__init__()
        maximum = math.sqrt(0.5)
        values = (0., *cutoffs, maximum)
        if len(cutoffs) < 1 or not all(math.isfinite(v) for v in values) or not all(b>a for a,b in zip(values,values[1:])):
            raise ValueError('Cutoffs must be strictly ordered inside (0, sqrt(0.5))')
        edges = torch.tensor(values)
        if not math.isfinite(temperature) or temperature <= 0 or padding < 0:
            raise ValueError('Positive temperature and nonnegative padding required')
        self.raw_intervals = nn.Parameter(torch.log(torch.expm1(edges.diff())),
                                         requires_grad=learnable)
        self.temperature = float(temperature)
        self.padding = int(padding)
        self.n_bands = len(cutoffs) + 1

    def cutoffs(self):
        increments = F.softplus(self.raw_intervals) + 1e-8
        return math.sqrt(0.5) * increments.cumsum(0)[:-1] / increments.sum()

    def masks(self, height, width, *, device, dtype):
        fy = torch.fft.fftfreq(height, device=device, dtype=dtype)
        fx = torch.fft.rfftfreq(width, device=device, dtype=dtype)
        radius = torch.sqrt(fy[:, None].square() + fx[None, :].square())
        lowpass = torch.sigmoid((self.cutoffs().to(dtype)[:, None, None] - radius) /
                               self.temperature)
        masks = torch.cat((lowpass[:1], lowpass[1:] - lowpass[:-1],
                           1 - lowpass[-1:]), dim=0)
        dc = torch.zeros_like(masks)
        dc[0] = 1
        return torch.where((radius == 0)[None], dc, masks)

    def forward(self, x):
        if x.ndim != 4 or x.dtype not in (torch.float32, torch.float64):
            raise ValueError('Expected float32/float64 [batch, channel, height, width]')
        if not torch.isfinite(x).all():
            raise ValueError('Observed images must be finite')
        h, w = x.shape[-2:]
        p = self.padding
        if min(h, w) < 2 or p >= min(h, w):
            raise ValueError('Reflection padding must be smaller than both image dimensions')
        padded = F.pad(x, (p, p, p, p), mode='reflect') if p else x
        hp, wp = padded.shape[-2:]
        masks = self.masks(hp, wp, device=x.device, dtype=x.dtype)
        spectrum = torch.fft.rfft2(padded, norm='ortho')
        bands = torch.fft.irfft2(spectrum[:, None] * masks[None, :, None],
                                s=(hp, wp), norm='ortho')
        if p:
            bands = bands[..., p:-p, p:-p]
        return bands  # [B, K, C, H, W], signed; never clip individual bands


class ChannelFrequencyComposer(nn.Module):
    """Decompose measured channels, learn bounded gains and fuse band features.

    Channel identities are categorical, not inferred wavelengths. Inputs must
    already share a registered pixel grid and consistent channel order. Missing
    channels are masked before the FFT and excluded from attention. Fusion is in
    feature space; it does not manufacture a new physical wavelength image.
    """

    def __init__(self, channel_names=('grayscale',), dimension=32, token_pool=1,
                 decomposition='fourier', **band_options):
        super().__init__()
        if not channel_names or len(set(channel_names)) != len(channel_names):
            raise ValueError('Distinct measured channel names required')
        if dimension < 4:
            raise ValueError('Feature dimension must be at least four')
        self.channel_names = tuple(channel_names)
        if token_pool not in (1,2,4) or decomposition not in ('fourier','identity','spatial'):
            raise ValueError('Invalid token pooling or decomposition')
        self.token_pool = token_pool
        self.decomposition = decomposition
        self.bands = FourierBands(**band_options)
        self.encoder = nn.Sequential(
            nn.Conv2d(1, 8, 3, padding=1), nn.GELU(),
            nn.AvgPool2d(2), nn.Conv2d(8, 16, 3, padding=1), nn.GELU(),
            nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(16, dimension))
        self.band_embedding = nn.Parameter(torch.zeros(self.bands.n_bands, dimension))
        self.channel_embedding = nn.Parameter(torch.zeros(len(channel_names), dimension))
        self.statistics = nn.Linear(3, dimension)
        self.attention = nn.Linear(dimension, 1)
        self.gain = nn.Linear(dimension, 1)
        nn.init.zeros_(self.attention.weight)
        nn.init.zeros_(self.attention.bias)
        nn.init.zeros_(self.gain.weight)
        nn.init.zeros_(self.gain.bias)

    def forward(self, images, channel_available=None):
        if images.ndim != 4 or images.shape[1] != len(self.channel_names):
            raise ValueError('Image channel count must match configured channel identities')
        b, c, h, w = images.shape
        available = (torch.ones(b, c, dtype=torch.bool, device=images.device)
                     if channel_available is None else channel_available)
        if available.shape != (b, c) or available.dtype != torch.bool:
            raise ValueError('Channel availability must be a boolean [batch, channel] tensor')
        if not available.any(-1).all():
            raise ValueError('At least one measured channel per sample is required')
        safe = torch.where(available[:, :, None, None], images, torch.zeros_like(images))
        if self.decomposition == 'fourier':
            bands = self.bands(safe)
        elif self.decomposition == 'spatial':
            # Retain the same frozen three-interval parameter tensor as the
            # Fourier arms so parameter counts and token capacity remain equal.
            bands = spatial_filter_bands(safe)
        else:
            # Capacity-matched control: K identical raw-image shares, no FFT.
            bands = safe[:, None].expand(-1,self.bands.n_bands,-1,-1,-1) / self.bands.n_bands
        k = bands.shape[1]
        stats = torch.stack((bands.mean((-2,-1)), bands.abs().mean((-2,-1)),
                             (bands.square().mean((-2,-1))+1e-8).sqrt()), -1)
        small = bands.reshape(b * k * c, 1, h, w)
        if self.token_pool>1:small=F.avg_pool2d(small,self.token_pool)
        tokens = self.encoder(small).reshape(b, k, c, -1) + self.statistics(stats)
        tokens = tokens + self.band_embedding[None, :, None] + self.channel_embedding[None, None]
        present = available[:, None].expand(b, k, c)
        logits = self.attention(torch.tanh(tokens)).squeeze(-1).masked_fill(~present, -torch.inf)
        weights = logits.flatten(1).softmax(-1).reshape(b, k, c)
        gains = (1 + 0.5 * torch.tanh(self.gain(torch.tanh(tokens)).squeeze(-1))) * present
        composition = (bands * gains[..., None, None]).sum(1)
        return {'bands': bands, 'reconstruction': bands.sum(1),
                'composed_channels': composition, 'gains': gains,
                'channel_band_weights': weights,
                'embedding': (tokens * weights[..., None]).sum((1, 2)),
                'cutoffs_cycles_per_pixel': (None if self.decomposition == 'spatial' else self.bands.cutoffs()),
                'spatial_sigmas_pixels': ((1.0, 3.0) if self.decomposition == 'spatial' else None),
                'channel_available': available}


class SpectralImageEncoder(nn.Module):
    """Fourier composition followed by the unchanged full image backbone.

    The same wrapper without Fourier separation is an explicit control. The
    auxiliary feature projection starts at zero and composition gains at one;
    all variants therefore start at the original backbone mapping. FFT and band
    statistics use full input resolution; only token CNN inputs are pooled.
    """
    def __init__(self, backbone, cfg):
        super().__init__()
        self.backbone = backbone
        self.chunk_size = cfg.encoder_chunk_size
        self.composer = ChannelFrequencyComposer(
            tuple(f'measured_channel_{i}' for i in range(cfg.image_channels)),
            dimension=32, token_pool=cfg.fourier_token_pool,
            decomposition=('identity' if cfg.image_encoder_type=='composition_control' else
                           'spatial' if cfg.image_encoder_type=='spatial_filter' else 'fourier'),
            cutoffs=cfg.fourier_cutoffs, temperature=cfg.fourier_temperature,
            padding=cfg.fourier_padding, learnable=cfg.image_encoder_type=='fourier_learned')
        self.feature_projection = nn.Linear(32,cfg.latent_dim,bias=False)
        nn.init.zeros_(self.feature_projection.weight)

    def _forward(self,x):
        out=self.composer(x)
        return self.backbone(out['composed_channels']) + self.feature_projection(out['embedding'])

    def forward(self,x):
        if self.chunk_size and len(x)>self.chunk_size:
            return torch.cat([self._forward(part) for part in x.split(self.chunk_size)],0)
        return self._forward(x)
