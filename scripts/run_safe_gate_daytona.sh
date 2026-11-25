#!/usr/bin/env bash
set -euo pipefail

ROOT=${1:-/home/daytona/ca-jepa}
RUN_ROOT=${2:-results/daytona_safe_gate_20261120}
cd "$ROOT"
mkdir -p "$RUN_ROOT"

export OMP_NUM_THREADS=4
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=4
export PYTHONHASHSEED=0

for policy in balanced conservative permissive ablation; do
  config="configs/public_256_safe_gate_${policy}_v1.yaml"
  output="$RUN_ROOT/$policy"
  echo "POLICY_START $policy $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  .venv/bin/python -m ca_jepa.cli suite \
    --config "$config" \
    --dataset data/public/processed_index_256 \
    --split-manifest results/continuation_20261119/splits.json \
    --output "$output" 2>&1 | tee "$RUN_ROOT/${policy}.log"
  echo "POLICY_DONE $policy $(date -u +%Y-%m-%dT%H:%M:%SZ)"
done

echo "MATRIX_DONE $(date -u +%Y-%m-%dT%H:%M:%SZ)"
