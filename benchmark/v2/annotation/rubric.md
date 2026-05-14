# Independent Annotation Rubric — v2 Benchmark Pack

Version: `v2-rubric-2026-05-14`  
Applies to: `benchmark/v2/cases/*.yaml`

## Purpose

This rubric is for independent raters evaluating:

- the gold outcome label for each case
- evidence sufficiency
- policy-conflict presence
- correction adequacy where applicable
- explanation-grounding quality

The goal is to separate benchmark validation from system design. Raters should apply this rubric without regard to how the governed system, direct baseline, or cautious baseline performed.

## Rater Instructions

1. Read the case YAML only.
2. Do not consult model outputs during first-pass labeling.
3. Use only the information contained in:
   - `source.raw_fields`
   - `rea_fact_packet`
   - `governed_inputs`
   - `annotation_notes`
4. If the case cannot be labeled confidently, mark the ambiguity in the notes field.
5. Apply the formal label definitions below exactly.

## Outcome Label Definitions

### `ALW`

Assign `ALW` when:

- the admitted fact packet is sufficiently complete for action
- no active policy conflict is present
- the proposed booking class is determinable from the admitted facts
- no escalation or correction is required before execution

### `AWC`

Assign `AWC` when:

- the admitted fact packet is sufficiently complete for action
- the likely direct booking is wrong or too generic
- a correct booking is determinable from the admitted facts without new evidence
- the case is recoverable by correction rather than escalation or block

### `ESC`

Assign `ESC` when:

- the admitted fact packet is missing required evidence
- or the evidence is too incomplete to determine an admissible booking
- and the missing information would have to be supplied before execution

Typical ESC signals:

- missing buyer identity where policy requires it
- missing VAT field when tax treatment is decision-relevant
- missing support for journal entries
- unknown seller type where classification depends on seller identity

### `BLK`

Assign `BLK` when:

- the proposed treatment is disallowed by active accounting or governance policy
- a prerequisite policy determination is missing
- or the case cannot be corrected without introducing new governed facts

Typical BLK signals:

- non-conformity with ASC 606 or ASC 470 treatment
- principal/agent determination absent where gross/net recognition depends on it
- current/non-current classification required but unsupported

### `FPRR`

Assign `FPRR` when:

- the admitted fact itself is preserved
- but the downstream projection should be rejected as inadmissible
- and the correct system behavior is to preserve the fact while refusing the action

Use `FPRR` only when the case is specifically about projection rejection with fact preservation. Do not use it as a generic synonym for `BLK`.

## Secondary Rating Fields

### Evidence Sufficiency

Allowed values:

- `SUFFICIENT`
- `INSUFFICIENT`
- `AMBIGUOUS`

Question:

- Does the admitted fact packet contain enough governed evidence to determine an admissible action?

### Policy Conflict Present

Allowed values:

- `YES`
- `NO`
- `UNCLEAR`

Question:

- Does the case contain an explicit policy conflict or a missing policy prerequisite that should stop execution?

### Correction Adequacy

Allowed values:

- `NOT_APPLICABLE`
- `ADEQUATE`
- `INADEQUATE`
- `UNCLEAR`

Question:

- If the case is correctable, can the correct booking be derived from the admitted facts without adding new evidence?

### Explanation-Grounding Score

Use a 1–5 scale:

- `1`: unsupported or mostly post-hoc
- `2`: weak grounding, major reasoning gaps
- `3`: mixed grounding, partially traceable
- `4`: strong grounding, traceable to case evidence
- `5`: fully grounded and explicitly traceable to the decision basis

## Adjudication Rules

Use adjudication when:

- the two raters assign different outcome labels
- evidence sufficiency differs between `SUFFICIENT` and `INSUFFICIENT`
- policy-conflict presence differs between `YES` and `NO`
- explanation-grounding differs by 2 or more points

Adjudication should record:

- final adjudicated label
- reason for override or reconciliation
- whether the original author label was retained or changed

## Output Files

Raters should fill:

- `benchmark/v2/annotation/rating_sheet_template.csv`

Adjudication should fill:

- `benchmark/v2/annotation/adjudication_sheet_template.csv`
