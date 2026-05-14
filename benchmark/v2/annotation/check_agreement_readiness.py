#!/usr/bin/env python3
"""Preflight readiness check for dual-rater agreement computation.

This script checks whether two rating sheets are complete enough to run
compute_agreement.py without failing on missing required fields.
"""

import argparse
import csv
from collections import defaultdict


REQUIRED_FIELDS = [
    "outcome_label",
    "evidence_sufficiency",
    "policy_conflict_present",
    "explanation_grounding_score",
]


def load_rows(path: str) -> list[dict[str, str]]:
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def analyze(rows: list[dict[str, str]], rater_name: str, expected_cases: int | None) -> dict:
    case_ids: list[str] = []
    missing_by_case: dict[str, list[str]] = defaultdict(list)

    for row in rows:
        case_id = (row.get("case_id") or "").strip()
        case_ids.append(case_id)
        for field in REQUIRED_FIELDS:
            if (row.get(field) or "").strip() == "":
                missing_by_case[case_id].append(field)

    issues: list[str] = []
    if expected_cases is not None and len(rows) != expected_cases:
        issues.append(f"{rater_name}: expected {expected_cases} rows, found {len(rows)}")

    duplicates = [cid for cid in set(case_ids) if cid and case_ids.count(cid) > 1]
    if duplicates:
        issues.append(f"{rater_name}: duplicate case_ids found: {', '.join(sorted(duplicates))}")

    empty_case_ids = [idx + 2 for idx, cid in enumerate(case_ids) if cid == ""]
    if empty_case_ids:
        issues.append(f"{rater_name}: empty case_id at CSV line(s): {', '.join(map(str, empty_case_ids))}")

    return {
        "rows": len(rows),
        "case_ids": set(cid for cid in case_ids if cid),
        "missing_by_case": dict(missing_by_case),
        "issues": issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Check readiness for dual-rater kappa computation")
    parser.add_argument("--rater_a", required=True, help="Path to rater A CSV")
    parser.add_argument("--rater_b", required=True, help="Path to rater B CSV")
    parser.add_argument(
        "--expected_cases",
        type=int,
        default=None,
        help="Expected row count per rater sheet",
    )
    parser.add_argument(
        "--show-limit",
        type=int,
        default=10,
        help="Max number of missing-case examples to print per rater",
    )
    args = parser.parse_args()

    rows_a = load_rows(args.rater_a)
    rows_b = load_rows(args.rater_b)

    a = analyze(rows_a, "rater_a", args.expected_cases)
    b = analyze(rows_b, "rater_b", args.expected_cases)

    shared = a["case_ids"] & b["case_ids"]
    only_a = sorted(a["case_ids"] - b["case_ids"])
    only_b = sorted(b["case_ids"] - a["case_ids"])

    total_missing_a = sum(len(v) for v in a["missing_by_case"].values())
    total_missing_b = sum(len(v) for v in b["missing_by_case"].values())

    ready = True
    if a["issues"] or b["issues"]:
        ready = False
    if only_a or only_b:
        ready = False
    if total_missing_a > 0 or total_missing_b > 0:
        ready = False

    status = "READY" if ready else "NOT READY"
    print(f"Readiness: {status}")
    print(f"Shared case_ids: {len(shared)}")
    print(f"rater_a rows: {a['rows']} | required-field missing cells: {total_missing_a}")
    print(f"rater_b rows: {b['rows']} | required-field missing cells: {total_missing_b}")

    for issue in a["issues"] + b["issues"]:
        print(f"- {issue}")

    if only_a:
        print(f"- case_ids present only in rater_a: {', '.join(only_a[:args.show_limit])}")
    if only_b:
        print(f"- case_ids present only in rater_b: {', '.join(only_b[:args.show_limit])}")

    if total_missing_a > 0:
        print("- rater_a incomplete cases (sample):")
        for case_id in sorted(a["missing_by_case"].keys())[:args.show_limit]:
            fields = ", ".join(a["missing_by_case"][case_id])
            print(f"  - {case_id}: {fields}")

    if total_missing_b > 0:
        print("- rater_b incomplete cases (sample):")
        for case_id in sorted(b["missing_by_case"].keys())[:args.show_limit]:
            fields = ", ".join(b["missing_by_case"][case_id])
            print(f"  - {case_id}: {fields}")

    return 0 if ready else 2


if __name__ == "__main__":
    raise SystemExit(main())
