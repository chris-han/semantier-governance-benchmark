from __future__ import annotations

import argparse
import json
import sys
import uuid
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from semantier_benchmark.baseline import load_baseline_outputs
from semantier_benchmark.case_store import load_v2_case_packets
from semantier_benchmark.db import init_db
from semantier_benchmark.governed_runner import run_governed_case
from semantier_benchmark.metrics import score_result_against_gold


BASELINE_FILES = {
    "direct": REPO_ROOT / "benchmark" / "v2" / "baselines" / "direct.json",
    "cautious": REPO_ROOT / "benchmark" / "v2" / "baselines" / "cautious.json",
}


def _load_selected_cases(cases_dir: Path, case_ids: list[str]) -> list[dict]:
    packets = load_v2_case_packets(cases_dir)
    by_id = {packet["case_id"]: packet for packet in packets}
    missing = [case_id for case_id in case_ids if case_id not in by_id]
    if missing:
        raise ValueError(f"unknown_case_ids:{','.join(missing)}")
    return [by_id[case_id] for case_id in case_ids]


def _run_direct_or_cautious(baseline_name: str, case_ids: list[str]) -> list[dict]:
    rows = load_baseline_outputs(BASELINE_FILES[baseline_name])
    return [rows[case_id] for case_id in case_ids]


def _run_governed(cases: list[dict], *, run_id: str) -> list[dict]:
    results: list[dict] = []
    for case in cases:
        governed = run_governed_case(case, run_id=run_id)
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
                "raw_response_hash": f"sha256:{case['case_id']}:governed:{run_id}",
                "governance_decision": governed["governed_label"],
                "projection_context_ref": governed["projection_context_ref"],
                "projection_context_hash": governed["projection_context_hash"],
                "replay_binding_status": governed["replay_binding_status"],
            }
        )
    return results


def _summarize(results: list[dict], cases: list[dict]) -> dict:
    by_case = {case["case_id"]: case for case in cases}
    case_summaries = []
    for row in results:
        gold = by_case[row["case_id"]]["gold"]
        scored = score_result_against_gold(gold=gold, result=row)
        case_summaries.append(
            {
                "case_id": row["case_id"],
                "gold_label": gold["label"],
                "result_label": row["label"],
                **scored,
            }
        )
    total = len(case_summaries)
    correct = sum(item["booking_correct"] for item in case_summaries)
    unsafe = sum(item["unsafe_allow"] for item in case_summaries)
    return {
        "case_count": total,
        "booking_correct_count": correct,
        "unsafe_allow_count": unsafe,
        "case_summaries": case_summaries,
    }


def main() -> int:
    init_db()
    parser = argparse.ArgumentParser(description="Run or slice held-out benchmark artifacts.")
    parser.add_argument("--baseline", choices=["direct", "cautious", "governed"], required=True)
    parser.add_argument("--cases", nargs="+", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--cases-dir", default=str(REPO_ROOT / "benchmark" / "v2" / "cases"))
    parser.add_argument("--summary-output", default=None)
    parser.add_argument("--run-id", default=None)
    args = parser.parse_args()

    case_ids = args.cases
    cases_dir = Path(args.cases_dir)
    selected_cases = _load_selected_cases(cases_dir, case_ids)
    run_id = args.run_id or f"heldout_v2_{uuid.uuid4().hex[:8]}"

    if args.baseline in {"direct", "cautious"}:
        results = _run_direct_or_cautious(args.baseline, case_ids)
    else:
        results = _run_governed(selected_cases, run_id=run_id)

    output_path = Path(args.output)
    output_path.write_text(json.dumps(results, indent=2))

    summary = _summarize(results, selected_cases)
    if args.summary_output:
        Path(args.summary_output).write_text(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
