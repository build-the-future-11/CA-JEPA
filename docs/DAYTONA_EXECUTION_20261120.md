# Daytona safe-gate execution record

Date: 20 November 2026.

## Admission and environment

- Authenticated Daytona organization: user-authorized browser login; no API key
  was created or stored in this repository.
- Account limits observed during admission: 4 CPU cores, 8 GB memory, and 10 GB
  disk per sandbox; 10 GB total concurrent memory.
- Frozen snapshot: `ca-jepa-cpu4-v1`, created from
  `daytonaio/sandbox:0.11.0` at the maximum admitted resources.
- Runner: `ca-jepa-safe-gate-20261120`, US target, 24-hour TTL.
- Remote Python: 3.11.14; PyTorch: 2.15.0+cu132; execution is CPU-only.
- Remote full test result: 120 passed in 7.03 seconds.

## Transfer integrity

The required code and 256-pixel processed public dataset were bundled locally,
split into recoverable 50 MB chunks after a monolithic upload was disconnected,
reassembled remotely, and verified before extraction.

Bundle SHA-256:

`13e7b41ecdfe840086faa5b033e1523bd88febec6fb3682f277a6e16a1215fee`

The extracted processed dataset occupied 651 MB. The initial bundle omitted the
`scripts/` directory, causing two test-collection errors. That 301 KB directory
was uploaded separately; the complete 120-test suite then passed. The failed
test attempt is an infrastructure/package-completeness record, not a successful
verification run.

## Declared run

`scripts/run_safe_gate_daytona.sh` executes balanced, conservative, permissive,
and no-harm ablation policies in that fixed order. Each policy declares five
seeds and writes to a separate evidence directory. Existing receipts are checked
and reused on resume; failures remain explicit.

A long-lived local CLI connection later received an HTTP 504, but the remote
training process and durable receipts continued. This does not add, remove, or
relabel a seed. Final completion counts and scientific findings belong in the
matrix report after every declared slot resolves.
