"""Shared causal input/output contract for future official video-model runs.

This adapter is executed independently of the uninstalled official models. It
does not turn an adapter check into a completed architecture benchmark.
"""
from __future__ import annotations

import numpy as np


def validate_folds(cases, folds):
    """Require the complete five-fold source plus one untouched-fit transfer roster.

    This checks development split integrity, not biological independence or
    confirmation. Each source case must appear in exactly one held-out fold.
    """
    if not cases or len(folds) != 6 or [f.get("fold") for f in folds] != list(range(6)):
        raise ValueError("Expected five ordered source folds and one transfer fold")
    source = {i for i, c in enumerate(cases) if c["domain"] != "SKOV3"}
    transfer = set(range(len(cases))) - source
    if not source or not transfer:
        raise ValueError("Source and transfer cases must both be present")
    seen: set[int] = set()
    for number, fold in enumerate(folds):
        for role in ("train", "test"):
            values = fold.get(role)
            if (not isinstance(values, list) or not values
                    or any(type(i) is not int or not 0 <= i < len(cases) for i in values)
                    or len(set(values)) != len(values)):
                raise ValueError("Invalid or duplicated fold indices")
        train, test = set(fold["train"]), set(fold["test"])
        if train != source - test or (number < 5 and not test <= source) or (number == 5 and test != transfer):
            raise ValueError("Incomplete or contaminated source/transfer split")
        train_groups = {cases[i]["group"] for i in train}
        test_groups = {cases[i]["group"] for i in test}
        if train_groups & test_groups:
            raise ValueError("Acquisition group crosses training and evaluation")
        for key, actual in (("training_groups", train_groups), ("test_groups", test_groups)):
            if key in fold and sorted(fold[key]) != sorted(actual):
                raise ValueError("Stored group labels do not match case identities")
        if number < 5:
            if seen & test:
                raise ValueError("Source case evaluated in more than one fold")
            seen |= test
    if seen != source:
        raise ValueError("Source cross-validation does not cover every source case")
    return {"source_cases": len(source), "transfer_cases": len(transfer), "folds": 6}


def encode_prefix(masks, areas, times, future):
    """Two observed frames, four channels, 64x64; no temporal interpolation.

    Channels: gap occupancy, supplied area/100, relative observation time, and
    requested relative horizon. Both model families must receive these tensors.
    """
    masks = np.asarray(masks)
    areas, times = np.asarray(areas, dtype=float), np.asarray(times, dtype=float)
    future = np.asarray(future, dtype=float)
    if masks.ndim != 4 or masks.shape[1:] != (2, 256, 256) or len(masks) == 0:
        raise ValueError("Expected nonempty (N,2,256,256) binary prefix masks")
    count = len(masks)
    if (areas.shape != (count, 2) or times.shape != (count, 2) or future.shape != (count,)
            or not np.isin(masks, [0, 1]).all() or not np.isfinite(areas).all()
            or np.any((areas < 0) | (areas > 100)) or not np.isfinite(times).all()
            or not np.isfinite(future).all() or np.any(times[:, 1] <= times[:, 0])
            or np.any(future <= times[:, 1])):
        raise ValueError("Invalid aligned causal prefix arrays")
    interval = times[:, 1] - times[:, 0]
    horizon = (future - times[:, 1]) / interval
    observation = (times - times[:, 1, None]) / interval[:, None]
    if not np.isfinite(horizon).all() or np.max(horizon) > np.finfo(np.float32).max:
        raise ValueError("Relative horizon cannot be represented")
    result = np.empty((count, 2, 4, 64, 64), dtype=np.float32)
    result[:, :, 0] = masks.reshape(count, 2, 64, 4, 64, 4).mean((3, 5))
    result[:, :, 1] = (areas / 100.)[:, :, None, None]
    result[:, :, 2] = observation[:, :, None, None]
    result[:, :, 3] = horizon[:, None, None, None]
    return result


def decode_occupancy(output):
    """Score only last output slot's occupancy channel, pooled to 8x8.

    Official-model training must pool the same slot differentiably and use
    unclipped output in its MSE loss. Clipping here is for reported predictions.
    No invented intermediate target or auxiliary-channel label is introduced.
    """
    output = np.asarray(output)
    if output.ndim != 5 or output.shape[1:] != (2, 4, 64, 64) or not np.isfinite(output).all():
        raise ValueError("Expected finite (N,2,4,64,64) official-model output")
    selected = output[:, -1, 0]
    return np.clip(selected.reshape(len(output), 8, 8, 8, 8).mean((2, 4)), 0, 1)
