from __future__ import annotations

import json
from typing import Any

from semantier_benchmark.artifact_hashing import canonical_json, content_hash
from semantier_benchmark.db import get_conn, now_iso


def _normalize_json(value: Any, fallback: Any) -> Any:
    return fallback if value is None else value


def create_snapshot(
    *,
    projection_context_ref: str,
    org_id: str,
    retrieval_query_hash: str,
    provider_ref: str = "release/benchmark",
    provider_version: str,
    adapter_version: str = "semgov_release_v1",
    selected_context: dict[str, Any],
    created_by: str,
    event_id: str | None = None,
    knowledge_version: str | None = None,
    tag_ontology_version: str | None = None,
    projection_bundle_version: str | None = None,
    constraint_bundle_version: str | None = None,
    admissibility_policy_version: str | None = None,
    rejected_items_summary: list[dict] | None = None,
    retrieved_source_refs: list[dict] | None = None,
    excluded_context_refs: list[dict] | None = None,
    selection_reason: str = "",
) -> dict[str, Any]:
    payload = {
        "projection_context_ref": projection_context_ref,
        "org_id": org_id,
        "event_id": event_id,
        "knowledge_version": knowledge_version,
        "tag_ontology_version": tag_ontology_version,
        "projection_bundle_version": projection_bundle_version,
        "constraint_bundle_version": constraint_bundle_version,
        "retrieval_query_hash": retrieval_query_hash,
        "provider_ref": provider_ref,
        "provider_version": provider_version,
        "adapter_version": adapter_version,
        "admissibility_policy_version": admissibility_policy_version,
        "rejected_items_summary": _normalize_json(rejected_items_summary, []),
        "retrieved_source_refs": _normalize_json(retrieved_source_refs, []),
        "selected_context": _normalize_json(selected_context, {}),
        "excluded_context_refs": _normalize_json(excluded_context_refs, []),
        "selection_reason": selection_reason,
        "created_by": created_by,
    }
    projection_context_hash = content_hash(payload)
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO projection_context_snapshots (
              projection_context_ref, projection_context_hash, org_id, event_id,
              knowledge_version, tag_ontology_version, projection_bundle_version,
              constraint_bundle_version, retrieval_query_hash, provider_ref, provider_version,
              adapter_version, admissibility_policy_version, rejected_items_summary_json,
              retrieved_source_refs_json, selected_context_json, excluded_context_refs_json,
              selection_reason, created_at, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                projection_context_ref,
                projection_context_hash,
                org_id,
                event_id,
                knowledge_version,
                tag_ontology_version,
                projection_bundle_version,
                constraint_bundle_version,
                retrieval_query_hash,
                provider_ref,
                provider_version,
                adapter_version,
                admissibility_policy_version,
                canonical_json(payload["rejected_items_summary"]),
                canonical_json(payload["retrieved_source_refs"]),
                canonical_json(payload["selected_context"]),
                canonical_json(payload["excluded_context_refs"]),
                selection_reason,
                now_iso(),
                created_by,
            ),
        )
    return {**payload, "projection_context_hash": projection_context_hash}


def load_snapshot(projection_context_ref: str) -> dict[str, Any] | None:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM projection_context_snapshots WHERE projection_context_ref = ?",
            (projection_context_ref,),
        ).fetchone()
    if not row:
        return None
    result = dict(row)
    result["rejected_items_summary"] = json.loads(result.pop("rejected_items_summary_json") or "[]")
    result["retrieved_source_refs"] = json.loads(result.pop("retrieved_source_refs_json") or "[]")
    result["selected_context"] = json.loads(result.pop("selected_context_json") or "{}")
    result["excluded_context_refs"] = json.loads(result.pop("excluded_context_refs_json") or "[]")
    return result


def verify_snapshot_hash(projection_context_ref: str) -> dict[str, Any]:
    row = load_snapshot(projection_context_ref)
    if not row:
        return {"status": "NOT_FOUND", "reason": "projection_context_ref_not_found"}
    payload = {
        "projection_context_ref": row["projection_context_ref"],
        "org_id": row["org_id"],
        "event_id": row.get("event_id"),
        "knowledge_version": row.get("knowledge_version"),
        "tag_ontology_version": row.get("tag_ontology_version"),
        "projection_bundle_version": row.get("projection_bundle_version"),
        "constraint_bundle_version": row.get("constraint_bundle_version"),
        "retrieval_query_hash": row["retrieval_query_hash"],
        "provider_ref": row.get("provider_ref") or "release/benchmark",
        "provider_version": row["provider_version"],
        "adapter_version": row.get("adapter_version") or "semgov_release_v1",
        "admissibility_policy_version": row.get("admissibility_policy_version"),
        "rejected_items_summary": row.get("rejected_items_summary", []),
        "retrieved_source_refs": row.get("retrieved_source_refs", []),
        "selected_context": row.get("selected_context", {}),
        "excluded_context_refs": row.get("excluded_context_refs", []),
        "selection_reason": row.get("selection_reason") or "",
        "created_by": row["created_by"],
    }
    recalculated = content_hash(payload)
    return {
        "status": "OK" if recalculated == row["projection_context_hash"] else "HASH_MISMATCH",
        "stored_hash": row["projection_context_hash"],
        "recalculated_hash": recalculated,
        "match": recalculated == row["projection_context_hash"],
    }

