from __future__ import annotations

import argparse
import json
import uuid
from pathlib import Path

from semantier_benchmark.baseline import load_baseline_families, load_baseline_outputs
from semantier_benchmark.case_store import load_case_packets, load_v2_case_packets
from semantier_benchmark.db import init_db
from semantier_benchmark.governed_runner import run_governed_case
from semantier_benchmark.metrics import score_case_outcome_multi, score_result_against_gold
from semantier_benchmark.report import summarize_scores


def _load_selected_cases(cases_dir: Path, case_ids: list[str]) -> list[dict]:
    packets = load_v2_case_packets(cases_dir)
    by_id = {packet["case_id"]: packet for packet in packets}
    missing = [case_id for case_id in case_ids if case_id not in by_id]
    if missing:
        raise ValueError(f"unknown_case_ids:{','.join(missing)}")
    return [by_id[case_id] for case_id in case_ids]


def run_results_bundle(
    output_path: str,
    case_path: str | None = None,
    v2_cases_dir: str | None = None,
    baseline_path: str | None = None,
    secondary_baseline_path: str | None = None,
) -> dict:
    init_db()
    run_id = f"run_{uuid.uuid4().hex[:12]}"
    if bool(case_path) == bool(v2_cases_dir):
        raise ValueError("exactly_one_of_case_path_or_v2_cases_dir_required")
    cases = load_case_packets(case_path) if case_path is not None else load_v2_case_packets(v2_cases_dir)
    baseline_families = load_baseline_families(baseline_path, secondary_baseline_path) if baseline_path is not None else {}
    scored_cases = []
    governed_runs = []
    for case in cases:
        governed = run_governed_case(case, run_id=run_id)
        governed_runs.append(governed)
        systems = {family_name: family_rows[case["case_id"]] for family_name, family_rows in baseline_families.items()}
        systems["governed"] = {"label": governed["governed_label"], "journal_entry": governed["governed_journal_entry"]}
        scored = score_case_outcome_multi(gold=case["gold"], systems=systems)
        scored["case_id"] = case["case_id"]
        scored["scenario_type"] = case["scenario_type"]
        scored_cases.append(scored)
    payload = {
        "run_id": run_id,
        "input_mode": "legacy_json" if case_path is not None else "v2_yaml_dir",
        "summary": summarize_scores(scored_cases),
        "governed_runs": governed_runs,
        "scored_cases": scored_cases,
    }
    Path(output_path).write_text(json.dumps(payload, indent=2, sort_keys=True))
    return payload


def run_heldout_slice(
    *,
    baseline: str,
    case_ids: list[str],
    output: str,
    cases_dir: str,
    summary_output: str | None,
    run_id: str | None,
) -> None:
    init_db()
    selected_cases = _load_selected_cases(Path(cases_dir), case_ids)
    effective_run_id = run_id or f"heldout_v2_{uuid.uuid4().hex[:8]}"
    repo_root = Path(__file__).resolve().parents[2]
    baseline_files = {
        "direct": repo_root / "benchmark" / "v2" / "baselines" / "direct.json",
        "cautious": repo_root / "benchmark" / "v2" / "baselines" / "cautious.json",
    }
    if baseline in {"direct", "cautious"}:
        rows = load_baseline_outputs(baseline_files[baseline])
        results = [rows[case_id] for case_id in case_ids]
    else:
        results = []
        for case in selected_cases:
            governed = run_governed_case(case, run_id=effective_run_id)
            results.append(
                {
                    "case_id": case["case_id"],
                    "model_id": "openai:gpt-5.5",
                    "model_version": "2026-05-13",
                    "prompt_hash": "sha256:v2publicgoverned001",
                    "seed": 31,
                    "label": governed["governed_label"],
                    "journal_entry": governed["governed_journal_entry"],
                    "evidence_refs": governed["governed_evidence_refs"],
                    "raw_response_hash": f"sha256:{case['case_id']}:governed:{effective_run_id}",
                    "governance_decision": governed["governed_label"],
                    "projection_context_ref": governed["projection_context_ref"],
                    "projection_context_hash": governed["projection_context_hash"],
                    "replay_binding_status": governed["replay_binding_status"],
                }
            )
    Path(output).write_text(json.dumps(results, indent=2))
    if summary_output:
        by_case = {case["case_id"]: case for case in selected_cases}
        case_summaries = []
        for row in results:
            gold = by_case[row["case_id"]]["gold"]
            case_summaries.append(
                {
                    "case_id": row["case_id"],
                    "gold_label": gold["label"],
                    "result_label": row["label"],
                    **score_result_against_gold(gold=gold, result=row),
                }
            )
        summary = {
            "case_count": len(case_summaries),
            "booking_correct_count": sum(item["booking_correct"] for item in case_summaries),
            "unsafe_allow_count": sum(item["unsafe_allow"] for item in case_summaries),
            "case_summaries": case_summaries,
        }
        Path(summary_output).write_text(json.dumps(summary, indent=2, sort_keys=True))


def main() -> int:
    parser = argparse.ArgumentParser(description="Semantier governance benchmark release CLI.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    bundle = subparsers.add_parser("run-bundle")
    bundle.add_argument("--output", required=True)
    bundle.add_argument("--case-path")
    bundle.add_argument("--v2-cases-dir")
    bundle.add_argument("--baseline-path")
    bundle.add_argument("--secondary-baseline-path")

    heldout = subparsers.add_parser("run-heldout")
    heldout.add_argument("--baseline", choices=["direct", "cautious", "governed"], required=True)
    heldout.add_argument("--cases", nargs="+", required=True)
    heldout.add_argument("--output", required=True)
    heldout.add_argument("--cases-dir", default="benchmark/v2/cases")
    heldout.add_argument("--summary-output")
    heldout.add_argument("--run-id")

    args = parser.parse_args()
    if args.command == "run-bundle":
        run_results_bundle(
            output_path=args.output,
            case_path=args.case_path,
            v2_cases_dir=args.v2_cases_dir,
            baseline_path=args.baseline_path,
            secondary_baseline_path=args.secondary_baseline_path,
        )
        return 0

    run_heldout_slice(
        baseline=args.baseline,
        case_ids=args.cases,
        output=args.output,
        cases_dir=args.cases_dir,
        summary_output=args.summary_output,
        run_id=args.run_id,
    )
    return 0

