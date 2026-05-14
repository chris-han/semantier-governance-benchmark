#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import yaml


REQUIRED_TOP_LEVEL = [
    "case_id",
    "version",
    "scenario_class",
    "source",
    "rea_fact_packet",
    "governed_inputs",
    "gold_outcome",
    "perturbation",
    "label_deterministic",
    "annotation_notes",
    "annotator",
    "annotation_date",
]


def _has_placeholder(value: object) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        s = value.strip().lower()
        return (
            s == ""
            or "tbd" in s
            or s == "null"
            or s == "unknown_source"
            or s == "tbd_policy_id"
        )
    if isinstance(value, list):
        if not value:
            return True
        return any(_has_placeholder(v) for v in value)
    if isinstance(value, dict):
        if not value:
            return True
        return any(_has_placeholder(v) for v in value.values())
    return False


def _check_case(path: Path) -> list[str]:
    errors: list[str] = []
    try:
        data = yaml.safe_load(path.read_text())
    except Exception as exc:
        return [f"{path.name}: YAML parse error: {exc}"]

    if not isinstance(data, dict):
        return [f"{path.name}: case must be a mapping"]

    for key in REQUIRED_TOP_LEVEL:
        if key not in data:
            errors.append(f"{path.name}: missing top-level field '{key}'")

    # deterministic label must be true before ready
    if data.get("label_deterministic") is not True:
        errors.append(f"{path.name}: label_deterministic must be true")

    # annotator must be non-placeholder
    if _has_placeholder(data.get("annotator")):
        errors.append(f"{path.name}: annotator is missing or placeholder")

    # Source and provenance checks
    source = data.get("source", {})
    if not isinstance(source, dict):
        errors.append(f"{path.name}: source must be a mapping")
    else:
        for field in ["dataset", "source_id", "source_file", "artifact_ref", "doi_or_url"]:
            if field not in source or _has_placeholder(source.get(field)):
                errors.append(f"{path.name}: source.{field} missing or placeholder")

    # Required REA completeness logic
    packet = data.get("rea_fact_packet", {})
    if not isinstance(packet, dict):
        errors.append(f"{path.name}: rea_fact_packet must be a mapping")
    else:
        ec = packet.get("evidence_completeness", {})
        if not isinstance(ec, dict):
            errors.append(f"{path.name}: rea_fact_packet.evidence_completeness missing")
        else:
            if "all_required_fields_present" not in ec:
                errors.append(f"{path.name}: evidence_completeness.all_required_fields_present missing")
            if "missing_fields" not in ec:
                errors.append(f"{path.name}: evidence_completeness.missing_fields missing")
            if _has_placeholder(ec.get("governance_note")):
                errors.append(f"{path.name}: evidence_completeness.governance_note missing or placeholder")

    # Scenario-specific checks
    scenario = data.get("scenario_class")
    gold = data.get("gold_outcome")
    perturbation = data.get("perturbation")

    if scenario == "positive":
        if gold != "ALW":
            errors.append(f"{path.name}: positive scenario should use gold_outcome ALW")
        if perturbation is not None:
            errors.append(f"{path.name}: positive scenario requires perturbation: null")
        gold_je = data.get("gold_je")
        if not isinstance(gold_je, dict):
            errors.append(f"{path.name}: positive scenario requires gold_je mapping")
        else:
            for field in ["debit_account", "credit_account", "amount"]:
                if _has_placeholder(gold_je.get(field)):
                    errors.append(f"{path.name}: gold_je.{field} missing or placeholder")
    else:
        if not isinstance(perturbation, dict):
            errors.append(f"{path.name}: non-positive scenario requires perturbation mapping")
        else:
            for field in ["type", "description", "what_direct_llm_does", "why_not_correctable"]:
                if field not in perturbation:
                    errors.append(f"{path.name}: perturbation.{field} missing")
            for field in ["type", "description", "what_direct_llm_does"]:
                if _has_placeholder(perturbation.get(field)):
                    errors.append(f"{path.name}: perturbation.{field} missing or placeholder")

    # Governance cues cannot be empty at ready time
    governed_inputs = data.get("governed_inputs", {})
    if not isinstance(governed_inputs, dict):
        errors.append(f"{path.name}: governed_inputs must be a mapping")
    else:
        cues = governed_inputs.get("classification_cues")
        if not isinstance(cues, list) or len(cues) == 0:
            errors.append(f"{path.name}: governed_inputs.classification_cues must be non-empty")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate readiness of v2p1 expansion cases")
    parser.add_argument(
        "--batch",
        default="benchmark/v2/expansion_case_ids_v2p1.csv",
        help="CSV with planned_case_id column",
    )
    parser.add_argument(
        "--cases-dir",
        default="benchmark/v2/cases",
        help="Directory containing case YAML files",
    )
    parser.add_argument(
        "--max-errors-per-file",
        type=int,
        default=8,
        help="Limit errors shown per file",
    )
    args = parser.parse_args()

    batch_path = Path(args.batch)
    cases_dir = Path(args.cases_dir)

    rows = list(csv.DictReader(batch_path.read_text().splitlines()))
    case_ids = [r["planned_case_id"].strip() for r in rows if r.get("planned_case_id")]

    all_errors: dict[str, list[str]] = {}
    missing_files: list[str] = []

    for case_id in case_ids:
        path = cases_dir / f"{case_id}.yaml"
        if not path.exists():
            missing_files.append(path.name)
            continue
        errs = _check_case(path)
        if errs:
            all_errors[path.name] = errs

    print(f"Checked cases: {len(case_ids)}")
    print(f"Missing files: {len(missing_files)}")
    print(f"Files with validation issues: {len(all_errors)}")

    if missing_files:
        print("\nMissing:")
        for name in missing_files:
            print(f"  - {name}")

    if all_errors:
        print("\nValidation issues:")
        for fname, errs in sorted(all_errors.items()):
            print(f"\n{fname}")
            for err in errs[: args.max_errors_per_file]:
                print(f"  - {err}")
            if len(errs) > args.max_errors_per_file:
                print(f"  - ... {len(errs) - args.max_errors_per_file} more")

    if missing_files or all_errors:
        print("\nREADY: NO")
        return 2

    print("\nREADY: YES")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
