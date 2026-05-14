# Semantier Governance Benchmark

Standalone release repository for the Semantier semantic-governance evaluation paper, benchmark artifacts, and supporting code.

## Contents

- `benchmark/v2/`: 30-case public-source-derived benchmark, baselines, annotation materials, schema, and source manifests
- `paper/kdd2026_agenticai_eval_submission/`: workshop submission source and compiled PDF
- `src/semantier_benchmark/`: minimal standalone Python package for loading cases, running the governed benchmark path, and scoring outputs

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .

semgov-benchmark run-heldout \
  --baseline governed \
  --cases v2_pos_zen_001 v2_awc_zen_001 \
  --output heldout.json \
  --summary-output heldout_summary.json
```

Run the benchmark bundle against all public-source-derived cases:

```bash
semgov-benchmark run-bundle \
  --v2-cases-dir benchmark/v2/cases \
  --baseline-path benchmark/v2/baselines/direct_all30.json \
  --secondary-baseline-path benchmark/v2/baselines/cautious_all30.json \
  --output bundle.json
```

## Data and licensing

This repository contains mixed-license materials. See `DATA_LICENSES.md` before reuse or redistribution.

## Notes

- The standalone code preserves the benchmark behavior used by the paper but intentionally does not include the full `semantier-runtime` system.
- The governed runner in this release is a minimal artifact-pinning benchmark harness designed for reproducibility of the published evaluation.

