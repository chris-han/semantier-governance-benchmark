#!/usr/bin/env python3
"""
Compute inter-rater agreement and Cohen's kappa for dual-rater annotation.

Usage:
    python compute_agreement.py \
        --rater_a rating_sheet_rater_a_all30_human.csv \
        --rater_b rating_sheet_rater_b_all30_human.csv \
        --output agreement_summary_all30_human_iaa_2026-05-14.md

Outputs:
    - Markdown summary with: outcome-label agreement, Cohen's kappa, optional field agreement
    - JSON agreement details for programmatic use
"""

import argparse
import csv
import json
from pathlib import Path
from dataclasses import dataclass


REQUIRED_FIELDS = [
    "outcome_label",
    "evidence_sufficiency",
    "policy_conflict_present",
    "explanation_grounding_score",
]


OPTIONAL_AGREEMENT_FIELDS = [
    "evidence_sufficiency",
    "policy_conflict_present",
    "correction_adequacy",
    "explanation_grounding_score",
]


@dataclass
class RaterRow:
    case_id: str
    rater_id: str
    outcome_label: str
    evidence_sufficiency: str
    policy_conflict_present: str
    correction_adequacy: str
    explanation_grounding_score: str
    confidence: str
    notes: str


def load_rater_csv(filepath: str) -> dict:
    """Load a rater CSV and return dict[case_id] = RaterRow."""
    rows = {}
    with open(filepath) as f:
        reader = csv.DictReader(f)
        for row in reader:
            case_id = row['case_id'].strip()
            rows[case_id] = RaterRow(
                case_id=case_id,
                rater_id=row.get('rater_id', '').strip(),
                outcome_label=row['outcome_label'].strip(),
                evidence_sufficiency=row['evidence_sufficiency'].strip(),
                policy_conflict_present=row['policy_conflict_present'].strip(),
                correction_adequacy=row['correction_adequacy'].strip(),
                explanation_grounding_score=row['explanation_grounding_score'].strip(),
                confidence=row['confidence_1_to_5'].strip() if 'confidence_1_to_5' in row else row.get('confidence', '').strip(),
                notes=row['notes'].strip(),
            )
    return rows


def validate_rater_completion(rater_rows: dict, rater_name: str, expected_cases: int | None = None) -> list:
    """Return a list of completeness errors for a rater sheet."""
    errors = []
    if expected_cases is not None and len(rater_rows) != expected_cases:
        errors.append(
            f"{rater_name}: expected {expected_cases} rows, found {len(rater_rows)}"
        )

    for case_id, row in sorted(rater_rows.items()):
        for field in REQUIRED_FIELDS:
            value = getattr(row, field)
            if value == "":
                errors.append(f"{rater_name}: {case_id} missing {field}")

    return errors


def cohens_kappa_from_labels(labels_a: list[str], labels_b: list[str]) -> float:
    """Compute Cohen's kappa directly from two equal-length label vectors."""
    if len(labels_a) != len(labels_b):
        raise ValueError("Label vectors must have the same length")
    if not labels_a:
        raise ValueError("Cannot compute kappa on empty label vectors")

    n = len(labels_a)
    labels = sorted(set(labels_a + labels_b))

    observed = sum(1 for a, b in zip(labels_a, labels_b) if a == b) / n

    p_a = {label: labels_a.count(label) / n for label in labels}
    p_b = {label: labels_b.count(label) / n for label in labels}
    expected = sum(p_a[label] * p_b[label] for label in labels)

    if expected == 1.0:
        # Degenerate case: both raters used one label only.
        return 1.0 if observed == 1.0 else 0.0

    return (observed - expected) / (1.0 - expected)


def compute_agreement(rater_a_dict: dict, rater_b_dict: dict) -> dict:
    """Compute agreement statistics."""
    # Find common cases
    common_cases = set(rater_a_dict.keys()) & set(rater_b_dict.keys())
    
    if not common_cases:
        raise ValueError("No overlapping cases between raters")
    
    # Extract outcome labels
    labels_a = [rater_a_dict[c].outcome_label for c in sorted(common_cases)]
    labels_b = [rater_b_dict[c].outcome_label for c in sorted(common_cases)]
    
    # Overall agreement on outcome label
    outcome_agreement = sum(1 for a, b in zip(labels_a, labels_b) if a == b) / len(labels_a)
    
    results = {
        'total_cases': len(common_cases),
        'cases_rated': sorted(common_cases),
        'outcome_label_agreement': round(outcome_agreement, 3),
        'disagreements': [],
    }
    
    # List disagreements
    for case_id in sorted(common_cases):
        a = rater_a_dict[case_id]
        b = rater_b_dict[case_id]
        if a.outcome_label != b.outcome_label:
            results['disagreements'].append({
                'case_id': case_id,
                'rater_a_label': a.outcome_label,
                'rater_b_label': b.outcome_label,
            })
    
    # Cohen's kappa (deterministic local implementation, no external dependency)
    results['cohens_kappa'] = round(cohens_kappa_from_labels(labels_a, labels_b), 3)

    # Optional field-level simple agreement and per-field Cohen's kappa
    optional_field_agreement = {}
    optional_field_kappa = {}
    for field in OPTIONAL_AGREEMENT_FIELDS:
        matches = 0
        total = 0
        labels_field_a = []
        labels_field_b = []
        for case_id in sorted(common_cases):
            a_val = getattr(rater_a_dict[case_id], field)
            b_val = getattr(rater_b_dict[case_id], field)
            if a_val == "" or b_val == "":
                continue
            total += 1
            labels_field_a.append(a_val)
            labels_field_b.append(b_val)
            if a_val == b_val:
                matches += 1
        if total > 0:
            optional_field_agreement[field] = round(matches / total, 3)
            optional_field_kappa[field] = round(
                cohens_kappa_from_labels(labels_field_a, labels_field_b), 3
            )
    results['optional_field_agreement'] = optional_field_agreement
    results['optional_field_kappa'] = optional_field_kappa
    
    return results


def format_markdown_summary(results: dict, rater_a_path: str, rater_b_path: str) -> str:
    """Format results as markdown."""
    md = []
    md.append("# Inter-Rater Agreement Summary")
    md.append("")
    md.append(f"**Generated in**: {Path('.').resolve()}")
    md.append(f"**Rater A**: {rater_a_path}")
    md.append(f"**Rater B**: {rater_b_path}")
    md.append("")
    
    md.append("## Agreement Statistics")
    md.append("")
    md.append(f"- **Total cases rated**: {results['total_cases']}")
    md.append(f"- **Outcome-label agreement**: {results['outcome_label_agreement']} ({results['outcome_label_agreement'] * 100:.1f}%)")
    
    md.append(f"- **Cohen's kappa**: {results['cohens_kappa']}")
    md.append("")
    md.append("_Interpretation: kappa > 0.81 = almost perfect, 0.61-0.80 = substantial, 0.41-0.60 = moderate, <= 0.40 = fair/slight_")

    if results.get('optional_field_agreement'):
        md.append("")
        md.append("## Optional Field Agreement")
        md.append("")
        for field, value in results['optional_field_agreement'].items():
            md.append(f"- **{field}**: {value} ({value * 100:.1f}%)")

    if results.get('optional_field_kappa'):
        md.append("")
        md.append("## Optional Field Cohen's Kappa")
        md.append("")
        for field, value in results['optional_field_kappa'].items():
            md.append(f"- **{field}**: {value}")
    
    md.append("")
    
    if results['disagreements']:
        md.append(f"## Disagreements ({len(results['disagreements'])} cases)")
        md.append("")
        for item in results['disagreements']:
            md.append(f"- **{item['case_id']}**: Rater A={item['rater_a_label']}, Rater B={item['rater_b_label']}")
    else:
        md.append("## Agreement")
        md.append("")
        md.append("**Perfect agreement**: All cases matched between raters.")
    
    md.append("")
    
    return "\n".join(md)


def main():
    parser = argparse.ArgumentParser(
        description="Compute inter-rater agreement and Cohen's kappa"
    )
    parser.add_argument("--rater_a", required=True, help="Path to rater A CSV")
    parser.add_argument("--rater_b", required=True, help="Path to rater B CSV")
    parser.add_argument("--output", default="agreement_summary.md", help="Output markdown file")
    parser.add_argument("--json", help="Optional JSON output file for programmatic use")
    parser.add_argument(
        "--expected_cases",
        type=int,
        default=12,
        help="Expected number of rated cases per rater (default: 12)",
    )
    
    args = parser.parse_args()
    
    # Load CSVs
    print(f"Loading {args.rater_a}...")
    rater_a = load_rater_csv(args.rater_a)
    print(f"  → {len(rater_a)} cases")
    
    print(f"Loading {args.rater_b}...")
    rater_b = load_rater_csv(args.rater_b)
    print(f"  → {len(rater_b)} cases")

    # Validate minimum completion criteria
    errors = []
    errors.extend(validate_rater_completion(rater_a, "rater_a", args.expected_cases))
    errors.extend(validate_rater_completion(rater_b, "rater_b", args.expected_cases))
    if errors:
        print("\nCompletion check failed:")
        for err in errors:
            print(f"  - {err}")
        raise SystemExit(2)
    
    # Compute agreement
    results = compute_agreement(rater_a, rater_b)
    
    # Write markdown
    md_text = format_markdown_summary(results, args.rater_a, args.rater_b)
    Path(args.output).write_text(md_text)
    print(f"\nWrote: {args.output}")
    
    # Write JSON if requested
    if args.json:
        Path(args.json).write_text(json.dumps(results, indent=2))
        print(f"Wrote: {args.json}")
    
    # Print to stdout
    print("\n" + "=" * 60)
    print(md_text)


if __name__ == '__main__':
    main()
