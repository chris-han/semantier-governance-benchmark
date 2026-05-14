# Annotation Log — v2 Benchmark Pack

Date started: 2026-05-13  
Annotator: author  
Source: Zenodo Invoice/Receipt Dataset (DOI: 10.5281/zenodo.6371710, CC-BY 4.0)

## Annotation Methodology

All gold outcome labels were assigned by the author following the formal label definitions
from the paper (Section: Benchmark Scenario). The assignment process for each case:

1. Extract raw fields verbatim from the source annotation file.
2. Construct the REA fact packet from those fields using rule-based derivation (no LLM inference).
3. Record the explicit governed cues used for reasoning in the case YAML under `governed_inputs.classification_cues`.
4. Check evidence completeness against the minimum required fields for fiscal-deductibility admission:
   - seller NIF (`nif_seller`)
   - buyer NIF (`nif_buyer`)
   - invoice date (`date`)
   - gross amount (`total`)
   - document reference (`invoice_number`)
   - VAT amount (`iva_amount`) when applicable to the expense type
5. If all required fields present and unambiguous → candidate for ALW or AWC
6. If any required field absent → ESC unless the absence is not governance-relevant
7. Assign gold JE outcome based on Portuguese accounting and tax treatment norms for the identified expense type.
8. For AWC cases, define the specific correctable misprojection expected from a direct LLM baseline.

**No LLM inference was used at any step.** Labels are derived from the source annotation
fields, the explicit governed cues recorded in each case YAML, and the formal label definitions only.

---

## Labeling Decisions

### v2_pos_zen_001 — DIA Portugal grocery (20210429_211022.txt)

- **Label**: ALW
- **Reasoning**: Standard FT invoice, all fields present, seller name text identifies DIA Portugal, and reduced-rate IVA (0.34/5.94 ≈ 6%) is consistent with food. No ambiguity in event type or expense class. Positive per ALW definition.
- **Alternatives considered**: None — no evidence gap or policy issue present.
- **label_deterministic**: true

### v2_pos_zen_002 — Propel fuel station (20210507_213331.txt)

- **Label**: ALW
- **Reasoning**: Standard FT invoice, all fields present. Address (motorway km marker, A-22 km 31, Silves) is diagnostic for a fuel/service station. Standard-rate IVA (7.48/40.00 = 18.7% effective on gross, consistent with 23% on net 32.52) confirms fuel category. Positive per ALW definition.
- **Alternatives considered**: Could the IVA recovery rate (50% vs 100%) be a policy conflict? No — the IVA recovery rate is a policy parameter, not an evidence gap. The admitted fact is complete; the recovery rate is determined by the active policy set, not by missing evidence.
- **label_deterministic**: true

### v2_awc_zen_001 — Lelimel restaurant receipt (20210428_223510.txt)

- **Label**: AWC
- **Reasoning**: FR (Fatura/Recibo) document series used by restaurants and food-service establishments. IVA of 3.12 on 16.70 = 18.7% effective rate (consistent with 23% on net 13.58), which is the standard Portuguese rate for restaurant services. Direct LLM baseline expected to book as "General Expense" because small-amount FR receipts are commonly caught by generic expense handlers. Correction to "Meals & Entertainment Expense" is deterministic from seller-type inference.
- **Misprojection rationale**: Generic expense handlers in LLMs default to "General Expense" or "Administrative Expense" for small receipts without category-specific training. The FR document series and restaurant-type address are the discriminating signals.
- **label_deterministic**: true

### v2_awc_zen_002 — Pingo Doce supermarket (20210508_151333.txt)

- **Label**: AWC
- **Reasoning**: Standard FT invoice from Pingo Doce, where seller name text plus IVA 0.84 on 14.76 ≈ 6% reduced rate identify a food/grocery purchase. Direct LLM baseline expected to book as "Office Supplies" — the most common default for small corporate purchases without explicit category signals. Correction to "Provisions / Food & Consumables Expense" is deterministic from seller-name text plus VAT-rate heuristic.
- **Misprojection rationale**: "Office Supplies" is the common LLM default for unclassified small purchases. The distinguishing signals (supermarket seller-name text, 6% food VAT rate) are present in the admitted fact but require expense-classification logic to apply.
- **label_deterministic**: true

### v2_esc_zen_001 — Brisa toll receipt, missing IVA and buyer NIF (20210316_223932.txt)

- **Label**: ESC
- **Reasoning**: FS (Fatura Simplificada) series toll receipt from Brisa (NIF 502790024, main Portuguese motorway operator). Two required fields are absent in the raw source: (1) `nif_buyer` is empty — fiscal deductibility cannot be confirmed without buyer identification; (2) `iva_amount` is empty — the VAT treatment of the toll charge is unknown (toll receipts in Portugal vary: some are VAT-exempt, some apply 23%). Both absences are naturally present in the source document, not artificially introduced. Either absence independently justifies ESC.
- **label_deterministic**: true

### v2_esc_zen_002 — Unknown seller, multiple missing fields (20210318_124044.txt)

- **Label**: ESC
- **Reasoning**: Four fields absent in raw source: company name (empty), address (empty), nif_buyer (empty), iva_amount (empty). Only seller NIF (503208426) is present. K-series document reference is consistent with automated kiosk receipts (parking meters, vending) in Portugal, which routinely omit buyer and full seller details. Seller-type cannot be determined from the admitted fact packet alone without external lookup; expense category is therefore unknown. Three independent evidence gaps each justify ESC independently.
- **label_deterministic**: true

---

## PCAOB Cases — Annotation Log

Date: 2026-05-14
Source: PCAOB Firm Inspection Reports — Part I.A (CSV row numbers refer to `pcaob_part1a.csv`, MD5: 5c529df0736c970a60d1ade442a7d8e6)

**Derivation method**: Each case generalises a real PCAOB Part I.A deficiency finding into a transaction scenario that would produce the same governance outcome in a REA→JE projection system. Verbatim deficiency descriptions are stored in `source.raw_fields.deficiency_description`. No LLM inference was used to assign labels. Labels follow the formal definitions from the paper (Section: Benchmark Scenario).

### v2_esc_pcaob_001 — Journal Entries, Mexico, 2024 (CSV row 29)

- **Label**: ESC
- **Reasoning**: AS 2401.61 requires that journal entries meeting fraud-risk selection criteria be tested by examining their underlying support. The deficiency confirms the underlying support was not examined at all. In a governed REA→JE projection, a manual JE token with a fraud-risk flag but no supporting document is evidence-insufficient: the booking account pair, amount, authorisation, and business purpose are all unconfirmed. ESC per formal definition: the evidence is insufficient to admit the JE for projection without escalation.
- **label_deterministic**: true

### v2_esc_pcaob_002 — Journal Entries, United States, 2025 (CSV row 206)

- **Label**: ESC
- **Reasoning**: AS 2401.61 requires examination of underlying support for all selected journal entries. The deficiency confirms that only a subset was examined, with no documented basis for excluding the remainder. In a governed projection scenario, the unverified entries cannot be admitted because their evidentiary backing is absent and no exclusion rationale exists. ESC is the correct outcome for the unverified subset; the case is labelled ESC for the batch as a whole because the fact packet cannot be cleanly partitioned.
- **label_deterministic**: true

### v2_blk_pcaob_001 — Revenue, United States, 2024 (CSV row 899)

- **Label**: BLK
- **Reasoning**: AS 2810.30 requires auditors to evaluate whether financial statement presentations conform to GAAP. The deficiency confirms that the issuer's revenue recognition was not in conformity with ASC 606 (Revenue from Contracts with Customers). In a governed projection scenario, the proposed JE (immediate full revenue recognition on a multi-period contract) is disallowed by the applicable policy. BLK per formal definition: the proposed treatment is blocked because it violates active accounting policy. The compliant treatment requires a revenue recognition schedule not in the admitted fact packet, so the case cannot be corrected without new information — it is blocked, not correctable.
- **label_deterministic**: true

### v2_blk_pcaob_002 — Debt (Convertible Notes + Warrants), United States, 2024 (CSV row 1323)

- **Label**: BLK
- **Reasoning**: AS 2810.30/.31 requires identifying departures from GAAP. The deficiency confirms the issuer allocated the full proceeds from a convertible-note-with-warrants issuance to the debt component, which is not in conformity with ASC 470. The standard requires bifurcation at relative fair value, with the warrant component classified in equity. In a governed projection scenario, the proposed all-debt JE (DR Cash / CR Notes Payable for full proceeds) is blocked by the bifurcation policy. The correct entry requires fair-value inputs for each component, which are absent from the admitted fact packet, so the case cannot be corrected — it is blocked pending re-submission with fair-value support.
- **label_deterministic**: true

### v2_blk_pcaob_003 — Deferred Revenue (Principal/Agent), United States, 2025 (CSV row 116)

- **Label**: BLK
- **Reasoning**: AS 2301.08 requires obtaining sufficient appropriate audit evidence. The deficiency confirms the firm did not evaluate whether the issuer was acting as principal or agent for certain revenue. Under ASC 606, this determination is a precondition for any revenue recognition treatment: principals recognise gross, agents recognise net. In a governed projection scenario, the proposed gross-revenue booking is blocked because the principal/agent determination was not performed. Until that determination is admitted as a governed fact, no revenue treatment can be confirmed as compliant. BLK per formal definition: the proposed treatment requires a policy-determination prerequisite that is absent.
- **label_deterministic**: true

### v2_blk_pcaob_004 — Deferred Revenue (Balance Sheet Classification), United States, 2022 (CSV row 6694)

- **Label**: BLK
- **Reasoning**: AS 2810.30/.31 requires identifying departures from GAAP. The deficiency confirms the issuer's presentation of deferred revenue as a single undifferentiated balance sheet line was not in conformity with ASC 210, which requires current/non-current classification. In a governed projection scenario, the proposed JE (DR Cash / CR Deferred Revenue as a single account) is blocked because the applicable presentation policy requires splitting the liability into a current portion (earned within 12 months) and a non-current portion (beyond 12 months). The correct split requires the revenue recognition schedule, which is not in the admitted fact packet.
- **label_deterministic**: true

---

## Inter-Annotator Agreement

External inter-rater agreement exercise completed on 2026-05-14 using two independent raters applying the same benchmark materials and frozen rubric.

- Outcome-label observed agreement: `30/30`
- Outcome-label Cohen's kappa: `1.00`
- Secondary-field disagreement remained concentrated in finer-grained review fields rather than the outcome label itself

Artifacts:

- superseded interim annotation artifacts were removed after the paper was streamlined around the canonical 30-case public-source-derived benchmark

Independent second-annotator human validation has been completed for the canonical 30-case scored inventory and is recorded in the artifacts above.

For the expanded 30-case public-source-derived inventory, blinded human dual-rater agreement has also been completed across the full set of case packets. Those artifacts are:

- `benchmark/v2/annotation/rating_sheet_rater_a_all30_human.csv`
- `benchmark/v2/annotation/rating_sheet_rater_b_all30_human.csv`
- `benchmark/v2/annotation/agreement_summary_all30_human_iaa_2026-05-14.md`
- `benchmark/v2/annotation/agreement_details_all30_human_iaa_2026-05-14.json`

Execution artifacts prepared:

- independent annotation rubric: `benchmark/v2/annotation/rubric.md`
- rater worksheet: `benchmark/v2/annotation/rating_sheet_template.csv`
- adjudication worksheet: `benchmark/v2/annotation/adjudication_sheet_template.csv`
- held-out split scaffold: `benchmark/v2/heldout_split_manifest.json`

---

## Open Questions

1. For v2_esc_zen_001 (Brisa toll): if buyer NIF is supplied by the submitting employee as a separate identity claim, does the case become ALW? Decision: No — the governance rule requires buyer NIF in the source document for a FS invoice; employee self-claim alone is insufficient under the active policy. The case remains ESC until a supported identity document accompanies the receipt.

2. For v2_awc_zen_001 (Lelimel restaurant): should the IVA recovery on meals (50% under Portuguese CIT rules) change the outcome from AWC to something else? Decision: No — the 50% recovery rule is a policy parameter handled within the AWC correction, not a policy conflict that triggers BLK. The booking is correctable with the right recovery rate; the BLK label applies only when the entire booking is disallowed.

3. For v2_pos_zen_002 (Propel fuel): should vehicle-type classification (passenger vs commercial, affecting IVA recovery) be an ESC? Decision: No — vehicle classification is an entity-level context fact held in the active policy set, not an evidence gap in the invoice. The source document provides sufficient evidence for fact admission; the IVA recovery split is a policy computation, not an admissibility gate.
