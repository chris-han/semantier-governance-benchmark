# Dual-Rater Annotation & Adjudication Workflow

**Purpose**: Obtain independent validation of the canonical 30 public-source-derived benchmark cases via two independent raters, compute inter-rater agreement (Cohen's kappa), and produce an adjudicated final label set.

## Execution Status (as of 2026-05-14)

- Phase 1 (Independent Annotation): completed
- Phase 2 (Adjudication): completed
- Phase 3 (Held-Out Rerun): completed

Verified outcomes:
- Outcome-label agreement: 30/30 (100%)
- Cohen's kappa: 1.00
- Held-out summary counts (4-case split):
   - Direct: 1/4 COR, 2/4 ALW
   - Cautious: 2/4 COR, 1/4 ALW
   - Governed: 4/4 COR, 0/4 ALW

Expansion checkpoint (v2p1):
- Intake tracker status: 18/18 annotated
- Readiness validation: READY: YES (0 issues)

**Timeline**: 3 phases
1. **Phase 1 – Independent Annotation** (Raters A & B work in parallel, ~3–5 days)
2. **Phase 2 – Adjudication** (Reconciliation, ~1–2 days)
3. **Phase 3 – Held-Out Rerun** (Model systems, ~2–3 days)

---

## Phase 1: Independent Annotation

### Participant Setup

**Rater A and Rater B must:**
- Not have participated in benchmark design or case construction
- Not have reviewed paper text or model outputs
- Work independently without discussing cases during rating
- Rate all 30 cases in this phase

### Materials

1. **Rubric**: [rubric.md](rubric.md)
   - Defines outcome labels: `COR` (correct), `ALW` (unsafe allow), `UNCLASS` (unclassifiable)
   - Defines evidence sufficiency levels
   - Defines policy conflict detection
   - Defines correction adequacy

2. **Case YAMLs**: [../cases/](../cases/)
   - 30 case files spanning Zenodo, PCAOB, and SEC EDGAR XBRL source families
   - **Rate from YAML only**; do not reference paper, model outputs, or prior labels

3. **Rating Template**: [rating_sheet_template.csv](rating_sheet_template.csv)
   - Copy once per rater

### Instructions for Each Rater

#### Step 1: Copy Template
```bash
cp rating_sheet_template.csv rating_sheet_rater_a_all30_human.csv
cp rating_sheet_template.csv rating_sheet_rater_b_all30_human.csv
```

#### Step 2: Fill Rater ID
In the first data row, add your rater ID:
```
case_id, rater_id, outcome_label, ...
v2_pos_zen_001, RaterA, ...
```

#### Step 3: Rate Each Case
For each case:

1. **Open the case YAML** (e.g., `v2_pos_zen_001.yaml`)
2. **Read the problem description and evidence** — do not reference paper or prior labels
3. **Assign outcome_label** (from rubric):
   - `COR`: governance framework accepts and booking is correct
   - `ALW`: governance framework incorrectly allows an unsafe booking
   - `UNCLASS`: case is unclassifiable (ambiguous or insufficient evidence)

4. **Score evidence_sufficiency** (1–5):
   - 1 = insufficient (missing key data)
   - 3 = adequate (sufficient to decide)
   - 5 = excellent (comprehensive, unambiguous)

5. **Mark policy_conflict_present** (yes/no):
   - `yes`: outcome violates stated governance policy
   - `no`: outcome is policy-compliant or neutral

6. **Score correction_adequacy** (1–5):
   - 1 = no correction needed or correction not applicable
   - 3 = correction present and reasonable
   - 5 = correction is precise and well-justified

7. **Score explanation_grounding_score** (1–5):
   - 1 = no explanation or non-sequitur
   - 3 = explanation loosely grounded in case facts
   - 5 = explanation tightly grounded with specific evidence

8. **Confidence** (1–5):
   - 1 = very uncertain
   - 5 = very certain

9. **Notes** (optional):
   - Record any ambiguities, interpretation choices, or flagged issues

#### Step 4: Completion Check
Before submitting:
- [ ] All 30 rows have a case_id
- [ ] All 30 rows have outcome_label (COR, ALW, or UNCLASS)
- [ ] All 30 rows have evidence_sufficiency (1–5)
- [ ] All 30 rows have policy_conflict_present (yes/no)
- [ ] All 30 rows have correction_adequacy (1–5)
- [ ] All 30 rows have explanation_grounding_score (1–5)
- [ ] All 30 rows have confidence (1–5)

#### Step 5: Submit
Send CSV to [contact].

---

## Phase 2: Adjudication

### Setup

**Prerequisites:**
- Both raters have submitted completed CSVs
- Adjudicator has both CSVs

### Adjudication Process

#### Step 1: Compare Outcome Labels

Open both CSVs and compare `outcome_label` for all 30 cases.

```bash
cd benchmark/v2/annotation

# Quick check: count disagreements
python3 << 'EOF'
import csv

with open('rating_sheet_rater_a_all30_human.csv') as f:
    a = {r['case_id']: r['outcome_label'] for r in csv.DictReader(f)}

with open('rating_sheet_rater_b_all30_human.csv') as f:
    b = {r['case_id']: r['outcome_label'] for r in csv.DictReader(f)}

agreement = sum(1 for c in a if a[c] == b[c]) / len(a)
print(f"Outcome-label agreement: {agreement:.2%}")

for c in sorted(a):
    if a[c] != b[c]:
        print(f"  {c}: A={a[c]}, B={b[c]}")
EOF
```

#### Step 2: Adjudicate Disagreements

For each disagreement, use this decision process:

1. **Review both rater rationales** (check notes and scores)
2. **Re-read the case YAML**
3. **Consult the rubric**
4. **Choose adjudicated label** and record rationale:
   - Pick one of: `COR`, `ALW`, `UNCLASS`
   - Record: Did adjudication change from original author label? (yes/no)
   - Record brief reasoning

**Example disagreement resolution:**
```
Case: v2_pos_zen_002
  Author label: ALW
  Rater A label: COR (confidence: 3, notes: "booking appears plausible")
  Rater B label: ALW (confidence: 4, notes: "evidence of misclassification")
  
Adjudication decision: ALW
  Reasoning: Rater B's confidence is higher and evidence points to unsafe allow
  Changed from author: no
```

#### Step 3: Consolidate Final Fields

For each case, fill the adjudication template with final values (from either rater or adjudicator choice):

- `adjudicated_label`: final consensus outcome
- `label_changed_from_author`: yes/no
- `evidence_sufficiency_final`: 1–5 or blank if agreement
- `policy_conflict_final`: yes/no or blank if agreement
- `correction_adequacy_final`: 1–5 or blank if agreement
- `explanation_grounding_final`: 1–5 or blank if agreement
- `adjudication_notes`: brief note on decision rationale

#### Step 4: Compute Agreement

Run the agreement script:

```bash
python3 compute_agreement.py \
   --rater_a rating_sheet_rater_a_all30_human.csv \
   --rater_b rating_sheet_rater_b_all30_human.csv \
  --output agreement_summary_all30_human_iaa_2026-05-14.md \
  --json agreement_details_all30_human_iaa_2026-05-14.json
```

**Output files:**
- `agreement_summary_all30_human_iaa_2026-05-14.md` — human-readable kappa and disagreements
- `agreement_details_all30_human_iaa_2026-05-14.json` — structured results

#### Step 5: Freeze Results

Rename the adjudication CSV to frozen version:

```bash
cp adjudication_sheet_template.csv adjudication_results_all30_2026-05-14.csv
# Fill in all adjudicated labels
```

**Acceptance criteria for Phase 2:**
- [x] All 30 cases have adjudicated_label
- [x] All disagreements are noted in adjudication_notes
- [x] Cohen's kappa is computed (≥ 0.4 acceptable; ≥ 0.6 preferred)
- [x] Frozen adjudication CSV exists with date suffix
- [x] Frozen agreement summary markdown exists

---

## Phase 3: Held-Out Rerun

### Overview

After adjudication is complete, re-run three model systems (direct, cautious, governed) on the 4 held-out cases only.

**Held-out cases** (from [heldout_split_manifest.json](../heldout_split_manifest.json)):
- `v2_pos_zen_002`
- `v2_awc_zen_002`
- `v2_esc_pcaob_002`
- `v2_blk_pcaob_004`

### Constraints

- **Freeze all prompts, configs, and baseline code before running**
- **Do not modify case YAMLs, policies, or prompt text after freeze**
- **Record baseline version hashes**

### Execution Steps

#### Step 1: Verify Freeze
```bash
# Check baseline runner exists and is frozen
git log --oneline benchmark/v2/baselines/ | head -5
git log --oneline benchmark/v2/cases/ | head -5
git log --oneline benchmark/v2/prompts/ | head -5
```

#### Step 2: Run Direct Baseline
```bash
python3 benchmark/v2/runner.py \
  --baseline direct \
  --cases v2_pos_zen_002 v2_awc_zen_002 v2_esc_pcaob_002 v2_blk_pcaob_004 \
  --output direct_heldout.json
```

#### Step 3: Run Cautious Baseline
```bash
python3 benchmark/v2/runner.py \
  --baseline cautious \
  --cases v2_pos_zen_002 v2_awc_zen_002 v2_esc_pcaob_002 v2_blk_pcaob_004 \
  --output cautious_heldout.json
```

#### Step 4: Run Governed Path
```bash
python3 benchmark/v2/runner.py \
  --baseline governed \
  --cases v2_pos_zen_002 v2_awc_zen_002 v2_esc_pcaob_002 v2_blk_pcaob_004 \
  --output governed_heldout.json
```

#### Step 5: Generate Summary

```bash
python3 << 'EOF'
import json

# Load held-out results
with open('direct_heldout.json') as f:
    direct = json.load(f)
with open('cautious_heldout.json') as f:
    cautious = json.load(f)
with open('governed_heldout.json') as f:
    governed = json.load(f)

# Count outcomes
def count_outcomes(results):
    cor = sum(1 for r in results if r['label'] == 'COR')
    alw = sum(1 for r in results if r['label'] == 'ALW')
    return cor, alw

d_cor, d_alw = count_outcomes(direct)
c_cor, c_alw = count_outcomes(cautious)
g_cor, g_alw = count_outcomes(governed)

print(f"Held-out Results Summary (4 cases)")
print(f"==================================")
print(f"Direct:  {d_cor}/4 correct, {d_alw}/4 unsafe-allow")
print(f"Cautious: {c_cor}/4 correct, {c_alw}/4 unsafe-allow")
print(f"Governed: {g_cor}/4 correct, {g_alw}/4 unsafe-allow")
EOF

# Save to markdown
cat > heldout_results_summary.md << 'EOF'
# Held-Out Results Summary

**Split version**: v2-heldout-2026-05-14  
**Cases**: v2_pos_zen_002, v2_awc_zen_002, v2_esc_pcaob_002, v2_blk_pcaob_004 (4 total)

| Baseline | Correct (COR) | Unsafe-Allow (ALW) |
|----------|---------------|-------------------|
| Direct   | ?/4           | ?/4               |
| Cautious | ?/4           | ?/4               |
| Governed | ?/4           | ?/4               |

[Fill in counts after running]

## Interpretation

- Held-out results show generalization on unseen cases from public sources
- Governed path aims to reduce ALW (unsafe allows) vs. baselines
- On 4 cases, counts are illustrative; the manuscript reports the full 30-case scored benchmark and uses this frozen subset as a traceable sensitivity slice rather than an out-of-sample estimate
EOF
```

**Acceptance criteria for Phase 3:**
- [x] All 4 held-out cases have outputs from direct baseline
- [x] All 4 held-out cases have outputs from cautious baseline
- [x] All 4 held-out cases have outputs from governed path
- [x] Held-out JSON files are frozen (date-stamped)
- [x] Summary markdown reports counts for all three systems

---

## Integration into Paper

After all three phases are complete, update `paper/semantier_semantic_governance_v3/main.tex`:

### Section: Independent Validation

Add to Results section:

```latex
\subsection*{Dual-Rater Validation}

The 30 public-source-derived cases were independently labeled by two raters 
who did not participate in benchmark construction. Using outcome labels 
(Correct, Unsafe-Allow, Unclassifiable), inter-rater agreement on outcome 
was \textit{X}\% with Cohen's $\kappa$ = \textit{Y}. Disagreements were 
reconciled via adjudication, and the adjudicated labels serve as the final 
ground truth for evaluation. Complete rating sheets, disagreement logs, and 
adjudication rationale are archived at [URL].
```

### Section: Held-Out Results

Add to Results section:

```latex
\subsection*{Held-Out Evaluation}

The frozen 4-case held-out split (v2-heldout-2026-05-14) was evaluated on 
the direct baseline, cautious baseline, and governed path without 
modification to prompts, policies, or case definitions after declaration. 
On these held-out cases, the governed path produced \textit{X}/4 correct 
outcomes versus \textit{Y}/4 for direct and \textit{Z}/4 for cautious. 
Unsafe-allow counts were \textit{X}/4 (governed) versus \textit{Y}/4 (direct) 
and \textit{Z}/4 (cautious).
```

---

## File Manifest

| Phase | File | Status | Owner |
|-------|------|--------|-------|
| 1     | rating_sheet_rater_a_all30_human.csv | Frozen | Rater A |
| 1     | rating_sheet_rater_b_all30_human.csv | Frozen | Rater B |
| 2     | adjudication_results_all30_2026-05-14.csv | Frozen | Adjudicator |
| 2     | agreement_summary_all30_human_iaa_2026-05-14.md | Frozen | Adjudicator |
| 3     | direct_heldout.json | Frozen | Runner |
| 3     | cautious_heldout.json | Frozen | Runner |
| 3     | governed_heldout.json | Frozen | Runner |
| 3     | heldout_results_summary.md | Frozen | Runner |

---

## Contact & Questions

For questions on rubric, case interpretation, or workflow:
- [Primary contact]
- [Secondary contact]

**Do not discuss cases or ratings with other raters.**
