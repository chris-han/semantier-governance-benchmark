from __future__ import annotations

import json
from typing import Any

from semantier_benchmark.artifact_hashing import canonical_json, content_hash
from semantier_benchmark.db import get_conn, now_iso
from semantier_benchmark.projection_context_store import load_snapshot, verify_snapshot_hash


def create_replay_binding(
    *,
    event_id: str,
    pins: dict[str, Any],
    projection_context_ref: str,
    projection_context_hash: str,
    resolution_trace: dict[str, Any],
    effects: Any,
    event_payload: Any,
    authority_source_manifest: list[dict] | None = None,
) -> dict[str, Any]:
    manifest = authority_source_manifest or []
    row = {
        "event_id": event_id,
        "ontology_version": pins.get("O_v"),
        "contract_version": pins.get("C_v"),
        "tag_ontology_version": pins.get("O_tag_v"),
        "knowledge_version": pins.get("K_v"),
        "projection_bundle_version": pins.get("Pi_v"),
        "constraint_bundle_version": pins.get("ConstraintBundle_v"),
        "precedence_graph_version": pins.get("PrecedenceGraph_v"),
        "resolution_rules_version": pins.get("ResolutionRules_v"),
        "projection_context_ref": projection_context_ref,
        "projection_context_hash": projection_context_hash,
        "authority_source_manifest_json": manifest,
        "authority_source_manifest_hash": content_hash(manifest),
        "resolution_trace_hash": content_hash(resolution_trace),
        "effect_hash": content_hash(effects),
        "event_hash": content_hash(event_payload),
        "created_at": now_iso(),
    }
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO replay_bindings (
              event_id, ontology_version, contract_version, tag_ontology_version, knowledge_version,
              projection_bundle_version, constraint_bundle_version, precedence_graph_version,
              resolution_rules_version, projection_context_ref, projection_context_hash,
              authority_source_manifest_json, authority_source_manifest_hash,
              resolution_trace_hash, effect_hash, event_hash, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                row["event_id"],
                row["ontology_version"],
                row["contract_version"],
                row["tag_ontology_version"],
                row["knowledge_version"],
                row["projection_bundle_version"],
                row["constraint_bundle_version"],
                row["precedence_graph_version"],
                row["resolution_rules_version"],
                row["projection_context_ref"],
                row["projection_context_hash"],
                canonical_json(row["authority_source_manifest_json"]),
                row["authority_source_manifest_hash"],
                row["resolution_trace_hash"],
                row["effect_hash"],
                row["event_hash"],
                row["created_at"],
            ),
        )
    return row


def get_replay_binding(event_id: str) -> dict[str, Any] | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM replay_bindings WHERE event_id = ?", (event_id,)).fetchone()
    if not row:
        return None
    result = dict(row)
    result["authority_source_manifest_json"] = json.loads(result.get("authority_source_manifest_json") or "[]")
    return result


def verify_replay_binding(event_id: str) -> dict[str, Any]:
    binding = get_replay_binding(event_id)
    if not binding:
        return {"status": "NOT_FOUND", "reason": "replay_binding_not_found"}
    ref = binding.get("projection_context_ref")
    snapshot = load_snapshot(ref) if ref else None
    if not ref or not snapshot:
        return {"status": "FAIL_CLOSED", "reason": "projection_context_snapshot_missing", "projection_context_ref": ref}
    hash_ver = verify_snapshot_hash(ref)
    if hash_ver.get("status") != "OK":
        return {"status": "FAIL_CLOSED", "reason": "projection_context_hash_mismatch", "projection_context_ref": ref}
    if snapshot.get("projection_context_hash") != binding.get("projection_context_hash"):
        return {"status": "FAIL_CLOSED", "reason": "projection_context_hash_mismatch_with_binding", "projection_context_ref": ref}
    required_pin_fields = [
        "knowledge_version",
        "projection_bundle_version",
        "resolution_rules_version",
        "precedence_graph_version",
    ]
    missing = [field for field in required_pin_fields if not binding.get(field)]
    if missing:
        return {"status": "FAIL_CLOSED", "reason": "missing_required_replay_pins", "missing": missing}
    manifest = binding.get("authority_source_manifest_json", [])
    manifest_hash = content_hash(manifest)
    stored_hash = binding.get("authority_source_manifest_hash") or manifest_hash
    if stored_hash != manifest_hash:
        return {"status": "FAIL_CLOSED", "reason": "authority_source_manifest_hash_mismatch"}
    return {
        "status": "OK",
        "event_id": event_id,
        "projection_context_ref": ref,
        "authority_source_manifest_hash": stored_hash,
        "authority_source_manifest_count": len(manifest),
    }

