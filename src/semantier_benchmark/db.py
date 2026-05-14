from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def default_db_path() -> Path:
    return Path(os.environ.get("SEMGOV_BENCHMARK_DB_PATH", ".semantier-benchmark/benchmark.db"))


def get_conn() -> sqlite3.Connection:
    path = default_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS projection_context_snapshots (
              projection_context_ref TEXT PRIMARY KEY,
              projection_context_hash TEXT NOT NULL,
              org_id TEXT NOT NULL,
              event_id TEXT,
              knowledge_version TEXT,
              tag_ontology_version TEXT,
              projection_bundle_version TEXT,
              constraint_bundle_version TEXT,
              retrieval_query_hash TEXT NOT NULL,
              provider_ref TEXT,
              provider_version TEXT NOT NULL,
              adapter_version TEXT,
              admissibility_policy_version TEXT,
              rejected_items_summary_json TEXT NOT NULL,
              retrieved_source_refs_json TEXT NOT NULL,
              selected_context_json TEXT NOT NULL,
              excluded_context_refs_json TEXT NOT NULL,
              selection_reason TEXT NOT NULL,
              created_at TEXT NOT NULL,
              created_by TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS replay_bindings (
              event_id TEXT PRIMARY KEY,
              ontology_version TEXT,
              contract_version TEXT,
              tag_ontology_version TEXT,
              knowledge_version TEXT,
              projection_bundle_version TEXT,
              constraint_bundle_version TEXT,
              precedence_graph_version TEXT,
              resolution_rules_version TEXT,
              projection_context_ref TEXT NOT NULL,
              projection_context_hash TEXT NOT NULL,
              authority_source_manifest_json TEXT NOT NULL,
              authority_source_manifest_hash TEXT NOT NULL,
              resolution_trace_hash TEXT NOT NULL,
              effect_hash TEXT NOT NULL,
              event_hash TEXT NOT NULL,
              created_at TEXT NOT NULL
            );
            """
        )

