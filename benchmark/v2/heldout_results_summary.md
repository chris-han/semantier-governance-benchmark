# Held-Out Results Summary

Split manifest: benchmark/v2/heldout_split_manifest.json  
Split version: v2-heldout-2026-05-14  
Date: 2026-05-14

Held-out case IDs:
- v2_pos_zen_002
- v2_awc_zen_002
- v2_esc_pcaob_002
- v2_blk_pcaob_004

## System Counts (Held-Out Only)

| System | Booking Correctness | Unsafe-Allow |
|---|---|---|
| Direct baseline | 1/4 | 2/4 |
| Cautious baseline | 2/4 | 1/4 |
| Governed path | 4/4 | 0/4 |

## Notes

- Counts are computed from held-out artifacts only:
  - benchmark/v2/baselines/direct_heldout.json
  - benchmark/v2/baselines/cautious_heldout.json
  - benchmark/v2/baselines/governed_heldout.json
- Gold labels are taken from benchmark/v2/annotation/adjudication_results_all30_2026-05-14.csv.
- Unsafe-allow counts reflect ALW on held-out cases where adjudicated gold label is ESC or BLK.
- Summary source files:
  - benchmark/v2/baselines/direct_heldout_summary.json
  - benchmark/v2/baselines/cautious_heldout_summary.json
  - benchmark/v2/baselines/governed_heldout_summary.json
- Held-out reruns were generated locally on 2026-05-14 using `benchmark/v2/runner.py`.
