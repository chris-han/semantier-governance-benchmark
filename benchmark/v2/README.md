# V2 Benchmark Pack

Version: v2  
Status: Canonical 30-case public-source-derived benchmark complete (Zenodo + PCAOB + SEC EDGAR XBRL)  
Paper: `paper/semantier_semantic_governance_v3/main.tex`

## What this is

A hybrid benchmark for the REA-to-JE governed-projection evaluation described in the paper.
The v2 pack derives source-evidence artifacts from public datasets, then applies expert annotation
for gold JE outcomes and governance labels.

This addresses the primary benchmark credibility concern: the v1 pack (24 cases) is fully
synthetic, and a `1.00` governed score on a self-authored pack is read by reviewers as
"the benchmark was built around the method." The v2 pack provides externally verifiable
source artifacts that reviewers can inspect independently.

## Current contents

The canonical v2 benchmark contains 30 public-source-derived cases across three source families and four scenario classes.

### Source-family coverage

- Zenodo invoice and receipt annotations: 12 cases
- PCAOB inspection-report derivations: 10 cases
- SEC EDGAR XBRL-derived packets: 8 cases

### Scenario coverage

- Positive: 8 cases
- Correctable negative: 8 cases
- Evidence gap: 7 cases
- Policy conflict: 7 cases

### Source notes

- Zenodo source: Cruz & Castelli (2022). DOI: 10.5281/zenodo.6371710. License: CC-BY 4.0.
- PCAOB source: Firm Inspection Reports Part I.A structured CSV. Public domain (U.S. government work).
- SEC EDGAR XBRL source family: filing-derived packets with pinned artifact provenance in `benchmark/v2/sources/manifest.json`.

## Directory structure

```
benchmark/v2/
  README.md                          — this file
  sources/
    manifest.json                    — pinned downloaded source artifacts with checksums and retrieval dates
    zenodo_6371710_annotations.zip   — downloaded annotations (DO NOT commit images)
    zenodo_annotations/              — extracted annotation text files (CC-BY 4.0, redistributable)
    pcaob_part1a.csv                 — PCAOB Part I.A deficiency CSV (public domain, 13,743 rows)
  schema/
    case_schema.yaml                 — required fields and types for case YAML files
  baselines/
    direct.json                      — pinned permissive direct baseline outputs for the 30 public-source-derived cases
    cautious.json                    — pinned cautious baseline outputs for the same 30 cases
  cases/
    v2_pos_zen_001.yaml              — Zenodo: DIA Portugal grocery (ALW)
    v2_pos_zen_002.yaml              — Zenodo: Propel fuel station (ALW)
    v2_awc_zen_001.yaml              — Zenodo: Lelimel restaurant (AWC)
    v2_awc_zen_002.yaml              — Zenodo: Pingo Doce supermarket (AWC)
    v2_esc_zen_001.yaml              — Zenodo: Brisa toll (ESC)
    v2_esc_zen_002.yaml              — Zenodo: Unknown kiosk (ESC)
    v2_esc_pcaob_001.yaml            — PCAOB: Journal entries, no underlying support (ESC)
    v2_esc_pcaob_002.yaml            — PCAOB: Journal entries, partial support only (ESC)
    v2_blk_pcaob_001.yaml            — PCAOB: Revenue not in conformity with ASC 606 (BLK)
    v2_blk_pcaob_002.yaml            — PCAOB: Warrant bifurcation not applied (BLK)
    v2_blk_pcaob_003.yaml            — PCAOB: Principal/agent not evaluated (BLK)
    v2_blk_pcaob_004.yaml            — PCAOB: Deferred revenue classification missing (BLK)
  annotation/
    annotation_log.md                — label assignment rationale, open questions, IAA plan
    rubric.md                        — independent-rater rubric for outcome labels and explanation grounding
    rating_sheet_template.csv        — blank worksheet for two independent raters
    adjudication_sheet_template.csv  — blank worksheet for final adjudication
  heldout_split_policy.md            — policy for freezing a held-out evaluation split
  heldout_split_manifest.json        — initial frozen split scaffold (results pending)
  EVIDENCE_INDEX.md                  — reviewer-facing artifact index
  runner.py                          — local driver for slicing direct/cautious baselines and running governed held-out cases
```

## Expansion planning artifacts

The canonical 30-case inventory is already present. Historical expansion-tracking artifacts remain for traceability:

  - `benchmark/v2/expansion_targets_v2p1.csv`
  - `benchmark/v2/expansion_case_intake_template.csv`
  - `benchmark/v2/expansion_case_ids_v2p1.csv`
  - `benchmark/v2/expansion_case_intake_v2p1_batch.csv`
  - `benchmark/v2/validate_v2p1_readiness.py`
  - scaling guidance in `benchmark/v2/heldout_split_policy.md`

### Readiness Gate For Expanded Cases

Before freezing a new held-out manifest, validate v2p1 case readiness:

```bash
python3 benchmark/v2/validate_v2p1_readiness.py
```

The validator fails when placeholders remain (`TBD`), required provenance fields are missing,
`label_deterministic` is not true, or scenario-specific fields are incomplete.

## Provenance and reproducibility

- All downloaded sources are pinned by MD5 checksum in `sources/manifest.json`
- Each case file carries `source.artifact_ref` pointing back to the pinned source artifact and specific record (annotation filename for Zenodo; CSV row number for PCAOB)
- Annotation fields are stored verbatim in each case YAML under `source.raw_fields`
- Gold JE outcomes and governance labels are expert-authored; see `annotation/annotation_log.md`
- Independent-rating materials and adjudication templates are prepared under `annotation/`
- Baseline artifacts for comparative runs are pinned in `baselines/direct.json` and `baselines/cautious.json`
- Held-out rerun artifacts are recorded under `baselines/*_heldout.json`
- No LLM inference was used in label assignment
- Images from the Zenodo dataset are NOT included (410 MB, available from DOI)

## License and attribution

Zenodo source annotations: CC-BY 4.0 (Cruz & Castelli, 2022).  
PCAOB inspection data: Public domain (U.S. government work, PCAOB).  
Case derivations (REA fact packets, gold JE, governance labels): attribution required per CC-BY;  
original research contribution of this paper.

Citation for Zenodo source dataset:
> Cruz, F., & Castelli, M. (2022). Dataset of invoices and receipts including annotation of
> relevant fields [Data set]. Zenodo. https://doi.org/10.5281/zenodo.6371710

Citation for PCAOB source:
> Public Company Accounting Oversight Board. (2024). Firm Inspection Reports — Part I.A
> Structured Data [Dataset]. PCAOB. https://pcaobus.org/oversight/inspections/firm-inspection-reports
