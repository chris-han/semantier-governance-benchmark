# Evidence Index — v2 Benchmark Pack

This index tells a reviewer where to find the artifacts needed to inspect provenance, annotation boundaries, and benchmark validation materials.

## Source Provenance

- Source manifest: `benchmark/v2/sources/manifest.json`
- Source dataset summary: `benchmark/v2/README.md`
- Zenodo extracted annotations: `benchmark/v2/sources/zenodo_annotations/`
- PCAOB source CSV: `benchmark/v2/sources/pcaob_part1a.csv`

## Case Definitions

- Case schema: `benchmark/v2/schema/case_schema.yaml`
- Case packets: `benchmark/v2/cases/*.yaml`

Each case YAML contains:

- `source.artifact_ref`
- `source.raw_fields`
- `rea_fact_packet`
- `governed_inputs`
- `gold_outcome`
- `gold_je`
- `annotation_notes`

## Annotation Boundary

Public artifacts provide:

- raw invoice/receipt annotation fields from Zenodo
- deficiency descriptions and row-level references from PCAOB

Author annotation provides:

- REA fact packets
- gold journal-entry outcomes
- governance labels
- deterministic labeling rationale

Primary files:

- author annotation log: `benchmark/v2/annotation/annotation_log.md`
- independent annotation rubric: `benchmark/v2/annotation/rubric.md`
- rating sheet template: `benchmark/v2/annotation/rating_sheet_template.csv`
- adjudication sheet template: `benchmark/v2/annotation/adjudication_sheet_template.csv`

## Baseline Artifacts

- permissive direct baseline: `benchmark/v2/baselines/direct.json`
- cautious baseline: `benchmark/v2/baselines/cautious.json`

## Held-Out Evaluation Scaffold

- split policy: `benchmark/v2/heldout_split_policy.md`
- frozen split manifest: `benchmark/v2/heldout_split_manifest.json`
- runner: `benchmark/v2/runner.py`
- held-out direct results: `benchmark/v2/baselines/direct_heldout.json`
- held-out cautious results: `benchmark/v2/baselines/cautious_heldout.json`
- held-out governed results: `benchmark/v2/baselines/governed_heldout.json`
- held-out summary: `benchmark/v2/heldout_results_summary.md`

Status:

- the split is frozen
- held-out comparative reruns are recorded for direct, cautious, and governed paths

## Paper Traceability

- manuscript: `paper/semantier_semantic_governance_v3/main.tex`
- submission notes: `paper/semantier_semantic_governance_v3/submission_notes.md`
- revision and execution tracking: `paper/semantier_semantic_governance_v3/revision_plan.md`

## Reviewer Checklist

An external reviewer can verify:

1. which public artifacts were used
2. which case ids derive from which source family
3. where author annotation begins
4. what the baseline outputs were
5. whether a held-out split has been frozen
6. whether independent human dual-rater agreement artifacts have been recorded

An external reviewer cannot yet verify:

1. a stronger out-of-sample rerun beyond the current frozen 4-case sanity subset embedded within the scored 30-case benchmark
