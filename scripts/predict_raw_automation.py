#!/usr/bin/env python3
"""Issue one experimental raw-image forecast with a hash-bound checkpoint."""
import argparse
import hashlib
import json
from pathlib import Path

import torch
from PIL import Image

from ca_jepa.automated_forecast import AutomatedForecaster


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--checkpoint-sha256", required=True)
    parser.add_argument("--images", nargs=2, type=Path, required=True)
    parser.add_argument("--times", nargs=2, type=float, required=True)
    parser.add_argument("--future", type=float, required=True)
    parser.add_argument("--damping", type=float, default=1.)
    parser.add_argument("--geometry-weight", type=float, default=1.)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    torch.set_num_threads(1)
    model = AutomatedForecaster(args.checkpoint, expected_sha256=args.checkpoint_sha256,
                                damping=args.damping, geometry_weight=args.geometry_weight)
    images = [Image.open(p).copy() for p in args.images]
    result = model.predict(images, args.times, args.future)
    result["inputs"] = [{"path": str(p), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in args.images]
    result["times"], result["future"] = args.times, args.future
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as handle:
        json.dump(result, handle, indent=2, allow_nan=False)
        handle.write("\n")
    print(json.dumps({"status": result["status"], "errors": result["errors"]}))


if __name__ == "__main__":
    main()
