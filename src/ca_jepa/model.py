"""Causal two-stream joint embedding prediction, with an explicit failure flag.

All prediction inputs are prefixes. Future images and outcomes are accepted only
by the separate loss functions, never by ``forward``. Times use ``time_unit``.
"""
from __future__ import annotations

import copy
import math
from dataclasses import dataclass
from typing import Any

import torch
from torch import Tensor, nn
from torch.nn import functional as F


@dataclass
class ModelConfig:
    image_channels: int = 1
    numerical_dim: int = 4
    metadata_dim: int = 2
    context_dim: int = 0
    widths: tuple[int, ...] = (32, 64, 128, 256)
    blocks_per_stage: int = 2
    latent_dim: int = 128
    numerical_hidden: int = 64
    metadata_hidden: int = 64
    dynamics_hidden: int = 256
    controller_hidden: int = 32
    adapter_rank: int = 4
    gate_floor: float = 0.05
    auxiliary_floor: float = 0.05
    sigma_min: float = 0.01
    outcome_scale: float = 1.0
    time_unit: float = 1.0
    max_step: float = 1.0
    hurdle: bool = True
    gate_mode: str = "learned"  # learned, fixed, visual, numerical
    latent_persistence: bool = False
    stem_stride: int = 1
    encoder_chunk_size: int = 0
    residual_prior: bool = False
    residual_bound: float = 0.25
    prior_sigma: float = 0.15
    image_encoder_type: str = "raw"
    fourier_cutoffs: tuple[float, ...] = (0.06, 0.18)
    fourier_temperature: float = 0.015
    fourier_padding: int = 8
    fourier_token_pool: int = 4
    safe_residual_gate: bool = False
    safe_gate_max: float = 0.5
    safe_gate_bias: float = -4.0
    safe_disagreement_scale: float = 3.0
    temporal_delta_fusion: bool = False
    temporal_delta_max: float = 0.5
    temporal_rate_normalization: bool = False
    exact_safe_median: bool = False
    learned_numerical_anchor: bool = False

    @classmethod
    def compact(cls, **kwargs):
        values: dict[str, Any] = dict(widths=(8, 16), blocks_per_stage=1, latent_dim=16,
                                      numerical_hidden=12, metadata_hidden=8,
                                      dynamics_hidden=32, controller_hidden=16, adapter_rank=2)
        values.update(kwargs)
        return cls(**values)

    def __post_init__(self):
        if not 0 <= self.gate_floor < 0.5 or not 0 <= self.auxiliary_floor < 1 / 3:
            raise ValueError("Probability floors must leave positive simplex mass")
        if min(self.outcome_scale, self.time_unit, self.max_step, self.sigma_min) <= 0:
            raise ValueError("Scales and time steps must be positive")
        if self.gate_mode not in {"learned", "fixed", "visual", "numerical"}:
            raise ValueError("Unknown gate mode")
        if self.stem_stride not in (1, 2, 4) or self.encoder_chunk_size < 0:
            raise ValueError("Invalid encoder stem/chunk configuration")
        if self.residual_bound <= 0 or self.prior_sigma <= self.sigma_min:
            raise ValueError("Invalid residual prior scales")
        if self.image_encoder_type not in {
            "raw", "composition_control", "fourier_fixed", "fourier_learned", "spatial_filter"
        }:
            raise ValueError("Unknown image encoder type")
        if self.fourier_token_pool not in (1,2,4) or self.fourier_padding<0:
            raise ValueError("Invalid Fourier pooling/padding")
        if not 0 < self.safe_gate_max <= 1 or self.safe_disagreement_scale <= 0:
            raise ValueError("Invalid safe residual gate configuration")
        if not 0 < self.temporal_delta_max <= 1:
            raise ValueError("Invalid temporal-delta fusion limit")
        if self.safe_residual_gate and not self.residual_prior:
            raise ValueError("The safe residual gate requires a causal residual prior")
        if self.temporal_delta_fusion and not self.safe_residual_gate:
            raise ValueError("Temporal-delta fusion is reserved for the safe residual model")
        if (self.exact_safe_median or self.learned_numerical_anchor) and not self.safe_residual_gate:
            raise ValueError("Exact/learned anchors require safe residual gating")
        if self.temporal_rate_normalization and not self.temporal_delta_fusion:
            raise ValueError("Temporal rates require temporal fusion")


def bounded_simplex(logits: Tensor, available: Tensor, floor: float) -> Tensor:
    """Zero for absent components, unit sum for every nonempty eligible set."""
    available = available.to(torch.bool).expand_as(logits)
    count = available.sum(-1, keepdim=True)
    safe_logits = logits.masked_fill(~available, torch.finfo(logits.dtype).min)
    probs = safe_logits.softmax(-1) * available
    return (floor + (1 - count * floor) * probs) * available


def _norm(channels):
    groups = min(8, channels)
    while channels % groups:
        groups -= 1
    return nn.GroupNorm(groups, channels)


class ResidualBlock(nn.Module):
    def __init__(self, incoming, outgoing, stride=1):
        super().__init__()
        self.body = nn.Sequential(nn.Conv2d(incoming, outgoing, 3, stride, 1, bias=False),
                                  _norm(outgoing), nn.GELU(),
                                  nn.Conv2d(outgoing, outgoing, 3, 1, 1, bias=False), _norm(outgoing))
        self.skip = (nn.Identity() if incoming == outgoing and stride == 1 else
                     nn.Conv2d(incoming, outgoing, 1, stride, bias=False))

    def forward(self, x):
        return F.gelu(self.body(x) + self.skip(x))


class ImageEncoder(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        layers = []
        incoming = cfg.image_channels
        self.chunk_size = cfg.encoder_chunk_size
        if cfg.stem_stride > 1:
            incoming = max(8, cfg.widths[0] // 2)
            layers.extend([nn.Conv2d(cfg.image_channels, incoming, 7, cfg.stem_stride, 3, bias=False),
                           _norm(incoming), nn.GELU()])
        for width in cfg.widths:
            for block in range(cfg.blocks_per_stage):
                layers.append(ResidualBlock(incoming, width, 2 if block == 0 else 1))
                incoming = width
        self.body = nn.Sequential(*layers, nn.AdaptiveAvgPool2d(1), nn.Flatten(),
                                  nn.Linear(incoming, cfg.latent_dim))

    def forward(self, x):
        if self.chunk_size and len(x) > self.chunk_size:
            return torch.cat([self.body(part) for part in x.split(self.chunk_size)], 0)
        return self.body(x)


class AdapterLinear(nn.Linear):
    """LoRA correction is inactive until an explicit prefix adaptation call."""
    def __init__(self, incoming, outgoing, rank):
        super().__init__(incoming, outgoing)
        self.adapter_A = nn.Parameter(torch.zeros(outgoing, rank), requires_grad=False)
        generator = torch.Generator().manual_seed(109)
        initial_b = torch.randn(incoming, rank, generator=generator) * 0.01
        self.adapter_B = nn.Parameter(initial_b.clone(), requires_grad=False)
        self.register_buffer("initial_B", initial_b)

    def forward(self, x):
        return F.linear(x, self.weight + self.adapter_A @ self.adapter_B.T, self.bias)

    @torch.no_grad()
    def reset_adapter(self):
        self.adapter_A.zero_()
        self.adapter_B.copy_(self.get_buffer("initial_B"))

    @torch.no_grad()
    def project_adapter(self, relative_cap=0.02):
        norm = (self.adapter_A @ self.adapter_B.T).norm()
        cap = relative_cap * self.weight.norm().clamp_min(1e-6)
        if norm > cap:
            self.adapter_A.mul_(cap / norm)


class Dynamics(nn.Module):
    def __init__(self, hidden, conditioning, cfg):
        super().__init__()
        self.cfg = cfg
        self.first = nn.Linear(hidden + conditioning + 1, cfg.dynamics_hidden)
        self.last = AdapterLinear(cfg.dynamics_hidden, hidden, cfg.adapter_rank)

    def forward(self, hidden, conditioning, interval):
        nsteps = max(1, math.ceil(float(interval.detach().max().cpu()) / self.cfg.max_step))
        remaining = interval
        for _ in range(nsteps):
            # Each sample uses the same maximal-step grid regardless of batch
            # companions. Inactive samples take a mathematically zero update.
            step = remaining.clamp(min=0, max=self.cfg.max_step)
            inp = torch.cat([hidden, conditioning, torch.log1p(step / self.cfg.time_unit)[:, None]], -1)
            hidden = hidden + (step / self.cfg.time_unit)[:, None] * self.last(F.gelu(self.first(inp)))
            remaining = remaining - step
        return hidden


class CAJEPA(nn.Module):
    def __init__(self, config: ModelConfig | None = None):
        super().__init__()
        self.config = config or ModelConfig()
        c = self.config
        self.encoder: nn.Module = ImageEncoder(c)
        self.target_encoder: nn.Module = copy.deepcopy(self.encoder).requires_grad_(False)
        self.metadata_encoder = nn.Sequential(nn.Linear(max(1, c.metadata_dim), c.metadata_hidden),
                                              nn.GELU(), nn.Linear(c.metadata_hidden, c.metadata_hidden))
        conditioning = c.metadata_hidden + c.context_dim
        self.visual_gru = nn.GRUCell(c.latent_dim + conditioning + 2, c.latent_dim)
        self.numerical_gru = nn.GRUCell(c.numerical_dim + conditioning + 2, c.numerical_hidden)
        self.visual_dynamics = Dynamics(c.latent_dim, conditioning, c)
        self.numerical_dynamics = Dynamics(c.numerical_hidden, conditioning, c)
        self.projection = nn.Sequential(nn.Linear(c.latent_dim, c.dynamics_hidden), nn.GELU(),
                                        nn.Linear(c.dynamics_hidden, c.latent_dim))
        self.visual_head = nn.Linear(c.latent_dim, 2)
        self.numerical_head = nn.Linear(c.numerical_hidden, 2)
        self.zero_head = nn.Linear(c.latent_dim + c.numerical_hidden + 2, 1)
        self.morphology_head = nn.Linear(c.latent_dim, 2)
        # Five directly auditable visual-support features are exposed only to
        # the safe gate. Existing model families remain unchanged.
        self.controller_feature_dim = c.metadata_dim + c.context_dim + 10 + (5 if c.safe_residual_gate else 0)
        self.gate = nn.Sequential(nn.Linear(self.controller_feature_dim, c.controller_hidden), nn.GELU(),
                                  nn.Linear(c.controller_hidden, 2))
        self.controller = nn.Sequential(nn.Linear(self.controller_feature_dim, c.controller_hidden), nn.GELU(),
                                        nn.Linear(c.controller_hidden, 3))
        self.delta_projection: nn.Linear | None = None
        self.delta_gate_logit: nn.Parameter | None = None
        if c.temporal_delta_fusion:
            # The temporal pathway uses the same visual encoder on causal
            # frame-to-frame changes. A zero-initialized projection makes the
            # evolved model exactly inherit the static-image model at issue
            # time; temporal evidence must earn influence during development.
            self.delta_projection = nn.Linear(c.latent_dim, c.latent_dim, bias=False)
            nn.init.zeros_(self.delta_projection.weight)
            self.delta_gate_logit = nn.Parameter(torch.tensor(-4.0))
        self.register_buffer("auxiliary_scales", torch.ones(3))
        if c.residual_prior:
            # Start at the same causal rate forecast, then learn bounded corrections.
            for head in (self.visual_head, self.numerical_head):
                nn.init.zeros_(head.weight); nn.init.zeros_(head.bias)
                with torch.no_grad(): head.bias[1] = math.log(math.expm1(c.prior_sigma-c.sigma_min))
            nn.init.zeros_(self.zero_head.weight); nn.init.zeros_(self.zero_head.bias)
        if c.safe_residual_gate:
            # Begin close to the numerical fallback. The gate can earn limited
            # authority from training evidence, never more than safe_gate_max.
            gate_output = self.gate[-1]
            assert isinstance(gate_output, nn.Linear)
            nn.init.zeros_(gate_output.weight)
            nn.init.zeros_(gate_output.bias)
            with torch.no_grad():
                gate_output.bias[0] = c.safe_gate_bias / 2
                gate_output.bias[1] = -c.safe_gate_bias / 2
        if c.image_encoder_type != "raw":
            from .spectral import SpectralImageEncoder
            # Construct additions after shared modules, in a private CPU RNG
            # context. Encoder changes must not change downstream initialization.
            with torch.random.fork_rng(devices=[]):
                torch.random.default_generator.manual_seed(torch.initial_seed()+104729)
                self.encoder = SpectralImageEncoder(self.encoder,c)
            self.target_encoder = copy.deepcopy(self.encoder).requires_grad_(False)

    def online_parameters(self):
        return [p for n, p in self.named_parameters()
                if p.requires_grad and not n.startswith("controller.") and not n.startswith("target_encoder.")]

    @torch.no_grad()
    def update_target(self, tau=0.99):
        if not 0 <= tau <= 1:
            raise ValueError("EMA tau must be in [0,1]")
        for target, online in zip(self.target_encoder.parameters(), self.encoder.parameters()):
            target.lerp_(online, 1 - tau)

    def auxiliary_weights(self, features, eligible, mode="context"):
        if mode == "fixed":
            logits = torch.zeros_like(eligible, dtype=features.dtype)
        elif mode == "global":
            logits = self.controller(torch.zeros_like(features))
        elif mode == "context":
            logits = self.controller(features.detach())
        else:
            raise ValueError(f"Unknown weight mode: {mode}")
        return bounded_simplex(logits, eligible, self.config.auxiliary_floor)

    def forward(self, batch):
        c = self.config
        images = batch["images"]
        b, t = images.shape[:2]
        times = batch["times"].to(images)
        future = batch["future_times"].to(images)
        image_mask = batch["image_mask"].bool()
        numerical_mask = batch["numerical_mask"].bool()
        clock_count = batch.get("clock_mask", torch.ones_like(image_mask)).sum(1).clamp_min(1)
        image_fraction = image_mask.float().sum(1)/clock_count
        numerical_fraction = numerical_mask.float().sum(1)/clock_count
        cutoff = batch.get("cutoff", times.max(1).values).to(images).reshape(b)
        if (times > cutoff[:, None]).any() or (future <= cutoff[:, None]).any():
            raise ValueError("Prediction input/target violates the prefix cutoff")
        if (times[:, 1:] < times[:, :-1]).any() or (future[:, 1:] <= future[:, :-1]).any():
            raise ValueError("Times must be ordered; forecast times strictly increasing")
        metadata = torch.nan_to_num(batch["metadata"].to(images))
        context = torch.nan_to_num(batch.get("context", images.new_zeros(b, t, c.context_dim)).to(images))
        numerical = torch.nan_to_num(batch["numerical"].to(images))
        # Canonical numerical feature 3 and the current context carry image
        # availability. A genuinely image-independent numerical anchor must
        # exclude those paths, not merely exclude visual pixels and zero-head
        # availability. Preserve legacy models and their retained experiments.
        numerical_context = context
        if c.learned_numerical_anchor:
            numerical = numerical.clone()
            if numerical.shape[-1] > 3:numerical[..., 3] = 0
            numerical_context = torch.zeros_like(context)
        rate_prior = None
        if c.residual_prior:
            if "raw_numerical" not in batch:
                raise ValueError("Residual forecasting requires unstandardized observed-prefix values")
            from .baselines import constant_rate
            rate_prior = constant_rate({**batch, "numerical": batch["raw_numerical"]}, nonnegative=False).to(images)
        clean = torch.nan_to_num(images) * image_mask[..., None, None, None]
        embeddings = self.encoder(clean.flatten(0, 1)).reshape(b, t, -1)
        embeddings = embeddings * image_mask[..., None]
        temporal_delta_gate = images.new_tensor(0.)
        if c.temporal_delta_fusion:
            assert self.delta_gate_logit is not None
            assert self.delta_projection is not None
            pair_mask = image_mask[:, 1:] & image_mask[:, :-1]
            delta_images = images.new_zeros(clean.shape)
            delta_images[:, 1:] = (clean[:, 1:] - clean[:, :-1]).abs()
            if c.temporal_rate_normalization:
                intervals = (times[:, 1:] - times[:, :-1]) / c.time_unit
                pair_mask = pair_mask & (intervals > 0)
                delta_images[:, 1:] /= intervals.clamp_min(1e-6)[..., None, None, None]
                delta_images = delta_images.clamp(0, 1)
            delta_embeddings = self.encoder(delta_images.flatten(0, 1)).reshape(b, t, -1)
            delta_embeddings = delta_embeddings * torch.cat(
                [pair_mask.new_zeros(b, 1), pair_mask], 1)[..., None]
            temporal_delta_gate = c.temporal_delta_max * torch.sigmoid(self.delta_gate_logit)
            embeddings = embeddings + temporal_delta_gate * self.delta_projection(delta_embeddings)
        meta_input = metadata if c.metadata_dim else images.new_zeros(b, 1)
        meta = self.metadata_encoder(meta_input)
        hv, hn = images.new_zeros(b, c.latent_dim), images.new_zeros(b, c.numerical_hidden)
        previous_visual_time = times[:, 0]
        previous_numerical_time = times[:, 0]
        for k in range(t):
            elapsed_v = torch.log1p((times[:, k] - previous_visual_time).clamp_min(0) / c.time_unit)[:, None]
            elapsed_n = torch.log1p((times[:, k] - previous_numerical_time).clamp_min(0) / c.time_unit)[:, None]
            cond = torch.cat([meta, context[:, k]], -1)
            new_v = self.visual_gru(torch.cat([embeddings[:, k], cond, image_mask[:, k, None].to(images), elapsed_v], -1), hv)
            numerical_cond = torch.cat([meta, numerical_context[:, k]], -1)
            new_n = self.numerical_gru(torch.cat([numerical[:, k], numerical_cond, numerical_mask[:, k, None].to(images), elapsed_n], -1), hn)
            hv = torch.where(image_mask[:, k, None], new_v, hv)
            hn = torch.where(numerical_mask[:, k, None], new_n, hn)
            previous_visual_time = torch.where(image_mask[:, k], times[:, k], previous_visual_time)
            previous_numerical_time = torch.where(numerical_mask[:, k], times[:, k], previous_numerical_time)
        conditioning_at_cutoff = torch.cat([meta, context[:, -1]], -1)
        if not c.latent_persistence:
            hv = self.visual_dynamics(hv, conditioning_at_cutoff, (cutoff - previous_visual_time).clamp_min(0))
        numerical_conditioning = torch.cat([meta, numerical_context[:, -1]], -1)
        hn = self.numerical_dynamics(hn, numerical_conditioning, (cutoff - previous_numerical_time).clamp_min(0))
        last_visual_index = (torch.arange(t, device=images.device)[None, :] * image_mask).amax(1)
        first_visual_index = image_mask.float().argmax(1)
        persisted_latent = embeddings[torch.arange(b, device=images.device), last_visual_index]
        available = torch.stack([image_mask.any(1), numerical_mask.any(1)], -1)
        if c.gate_mode == "visual":
            available = available & available.new_tensor([True, False])
        if c.gate_mode == "numerical":
            available = available & available.new_tensor([False, True])
        def age(mask):
            last = times.masked_fill(~mask, -torch.inf).max(1).values
            return torch.log1p(torch.where(mask.any(1), cutoff - last, cutoff - times[:, 0]).clamp_min(0) / c.time_unit)
        base_features = torch.cat([metadata, context[:, -1], image_fraction[:, None],
                                   numerical_fraction[:, None], age(image_mask)[:, None],
                                   age(numerical_mask)[:, None],
                                   torch.log1p((cutoff - times[:, 0]).clamp_min(0) / c.time_unit)[:, None]], -1)
        if c.safe_residual_gate:
            row = torch.arange(b, device=images.device)
            first_image, last_image = clean[row, first_visual_index], clean[row, last_visual_index]
            latest_contrast = last_image.flatten(1).std(-1)
            edge_energy = 0.5 * ((last_image[..., 1:] - last_image[..., :-1]).abs().flatten(1).mean(-1)
                                 + (last_image[..., 1:, :] - last_image[..., :-1, :]).abs().flatten(1).mean(-1))
            prefix_change = (last_image - first_image).abs().flatten(1).mean(-1)
            pair_mask = image_mask[:, 1:] & image_mask[:, :-1]
            temporal = (clean[:, 1:] - clean[:, :-1]).abs().flatten(2).mean(-1)
            temporal_change = (temporal * pair_mask).sum(1) / pair_mask.sum(1).clamp_min(1)
            encoder_drift = (embeddings[row, last_visual_index] - embeddings[row, first_visual_index]).square().mean(-1).sqrt()
            visual_support_features = torch.log1p(torch.stack(
                [latest_contrast, edge_energy, prefix_change, temporal_change, encoder_drift], -1).clamp_min(0))
            visual_support_features = visual_support_features * image_mask.any(1, keepdim=True)
            base_features = torch.cat([base_features, visual_support_features], -1)
        outputs: dict[str, list[Tensor]] = {key: [] for key in ("mu", "sigma", "weights", "zero_logit", "count_log", "presence_logit", "latent", "controller_features", "disagreement", "correction_gate", "support_score", "baseline_point", "proposed_correction", "safe_point")}
        previous_time = cutoff
        for k in range(future.shape[1]):
            future_context = batch.get("future_context", None)
            cx = context[:, -1] if future_context is None else future_context[:, k].to(images)
            cond = torch.cat([meta, cx], -1)
            dt = future[:, k] - previous_time
            if not c.latent_persistence:
                hv = self.visual_dynamics(hv, cond, dt)
            numerical_cond = torch.cat([meta, torch.zeros_like(cx) if c.learned_numerical_anchor else cx], -1)
            hn = self.numerical_dynamics(hn, numerical_cond, dt)
            heads = torch.stack([self.visual_head(hv), self.numerical_head(hn)], -2)
            mu, sigma = heads[..., 0], c.sigma_min + F.softplus(heads[..., 1])
            visual_zero_available = available[:, 0, None] if not c.safe_residual_gate else torch.zeros_like(available[:, 0, None])
            zero_input = torch.cat([hv * visual_zero_available, hn * available[:, 1, None], available.to(images)], -1)
            if c.learned_numerical_anchor:
                # The numerical anchor must not depend on image availability.
                numerical_available = torch.stack([torch.zeros_like(available[:, 0]), available[:, 1]], -1)
                zero_input = torch.cat([torch.zeros_like(hv), hn, numerical_available.to(images)], -1)
            zero_logit = self.zero_head(zero_input).squeeze(-1)
            baseline_point = images.new_zeros(b)
            proposed_correction = images.new_zeros(b)
            correction_gate = images.new_zeros(b)
            support_score = images.new_zeros(b)
            safe_point = images.new_zeros(b)
            if rate_prior is not None:
                usable_prior = numerical_mask.any(1)
                anchor = torch.nan_to_num(rate_prior[:, k]).clamp_min(0)
                prior_zero = torch.where(rate_prior[:, k] <= 0, 5., -5.)
                zero_logit = zero_logit + torch.where(usable_prior, prior_zero, 0.)
                # Keep a differentiable starting point even when the rate prior closes.
                point = (anchor.clamp_min(1e-4*c.outcome_scale)[:, None] + c.residual_bound*c.outcome_scale*torch.tanh(heads[..., 0])).clamp_min(1e-6*c.outcome_scale)
                p0 = zero_logit.sigmoid() if c.hurdle else torch.zeros_like(zero_logit)
                positive_q = ((.5-p0)/(1-p0).clamp_min(1e-7)).clamp(1e-6,1-1e-6)
                zq = math.sqrt(2)*torch.erfinv(2*positive_q-1)
                centered_mu = (point/c.outcome_scale).log()-sigma*zq[:, None]
                mu = torch.where(usable_prior[:, None], centered_mu, mu)
                baseline_point = anchor
                if c.learned_numerical_anchor:
                    baseline_point = torch.where(p0 < .5, point[:, 1], torch.zeros_like(anchor))
            disagreement = (mu[:, 0] - mu[:, 1]).abs() / (sigma.square().sum(-1) + 1e-8).sqrt()
            features = torch.cat([base_features, mu.detach(), sigma.detach(), disagreement.detach()[:, None]], -1)
            logits = self.gate(features.detach()) if c.gate_mode == "learned" else torch.zeros_like(mu)
            if c.safe_residual_gate:
                corrected = (baseline_point + c.residual_bound*c.outcome_scale*torch.tanh(heads[:, 0, 0])).clamp_min(1e-6*c.outcome_scale)
                proposed_correction = corrected - baseline_point
                component_points = torch.stack([corrected, baseline_point.clamp_min(1e-6*c.outcome_scale)], -1)
                mu = (component_points/c.outcome_scale).log()-sigma*zq[:, None]
                disagreement = (mu[:, 0] - mu[:, 1]).abs() / (sigma.square().sum(-1) + 1e-8).sqrt()
                features = torch.cat([base_features, mu.detach(), sigma.detach(), disagreement.detach()[:, None]], -1)
                logits = self.gate(features.detach())
                support_score = (image_fraction * torch.exp(-disagreement.detach()/c.safe_disagreement_scale)).clamp(0, 1)
                correction_gate = c.safe_gate_max * torch.sigmoid(logits[:, 0]-logits[:, 1]) * support_score
                correction_gate = torch.where(available[:, 0] & numerical_mask.any(1), correction_gate, torch.zeros_like(correction_gate))
                weights = torch.stack([correction_gate, 1-correction_gate], -1)
                safe_point = baseline_point + correction_gate * proposed_correction
                if c.exact_safe_median:
                    # Two components share the declared median, so their mixture
                    # has that same median. A mixture weight alone does not bound
                    # its quantile by gate * correction. Closed numerical anchors
                    # remain closed; images cannot override the numerical hurdle.
                    safe_point = torch.where(p0 < .5, safe_point, torch.zeros_like(safe_point))
                    mu = (safe_point.clamp_min(1e-6*c.outcome_scale)[:, None]/c.outcome_scale).log()-sigma*zq[:, None]
            else:
                weights = bounded_simplex(logits, available, c.gate_floor)
            morphology = self.morphology_head(hv)
            values = dict(mu=mu, sigma=sigma, weights=weights, zero_logit=zero_logit,
                          count_log=morphology[:, 0], presence_logit=morphology[:, 1],
                          latent=persisted_latent if c.latent_persistence else self.projection(hv),
                          controller_features=features, disagreement=disagreement,
                          correction_gate=correction_gate, support_score=support_score,
                          baseline_point=baseline_point, proposed_correction=proposed_correction,
                          safe_point=safe_point)
            for key, value in values.items():
                outputs[key].append(value)
            previous_time = future[:, k]
        result = {key: torch.stack(value, 1) for key, value in outputs.items()}
        failure = ~available.any(-1)
        if c.safe_residual_gate:
            # Without the numerical fallback there is no safe forecast to amend.
            failure = ~numerical_mask.any(1)
        result.update(embeddings=embeddings, available=available, failure=failure,
                      temporal_delta_gate=temporal_delta_gate)
        return result


def mixture_mean(output, scale=1.0, hurdle=True):
    exponent = torch.where(output["weights"] > 0, output["mu"] + output["sigma"].square() / 2, -torch.inf)
    value = scale * (output["weights"] * torch.exp(exponent)).sum(-1)
    return value * torch.sigmoid(-output["zero_logit"]) if hurdle else value


@torch.no_grad()
def mixture_quantile(output, q=0.5, scale=1.0, hurdle=True, iterations=64):
    """Bisection of the complete hurdle/lognormal mixture, not its moments."""
    if not 0 < q < 1:
        raise ValueError("q must be strictly between 0 and 1")
    mu, sigma, weights = output["mu"], output["sigma"], output["weights"]
    p0 = torch.sigmoid(output["zero_logit"]) if hurdle else torch.zeros_like(mu[..., 0])
    positive_q = ((q - p0) / (1 - p0).clamp_min(1e-12)).clamp(1e-7, 1 - 1e-7)
    present = weights > 0
    lo = (mu - 12 * sigma).masked_fill(~present, torch.inf).amin(-1)
    hi = (mu + 12 * sigma).masked_fill(~present, -torch.inf).amax(-1)
    lo = torch.where(present.any(-1), lo, 0)
    hi = torch.where(present.any(-1), hi, 1)
    for _ in range(iterations):
        middle = (lo + hi) / 2
        cdf = (weights * (0.5 * (1 + torch.erf((middle[..., None] - mu) / (sigma * math.sqrt(2)))))).sum(-1)
        lo = torch.where(cdf < positive_q, middle, lo)
        hi = torch.where(cdf >= positive_q, middle, hi)
    result = torch.where(q <= p0, 0, scale * ((lo + hi) / 2).exp())
    if "failure" in output:
        result = result.masked_fill(output["failure"][:, None], torch.nan)
    return result
