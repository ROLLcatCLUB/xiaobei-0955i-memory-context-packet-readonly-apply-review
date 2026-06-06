#!/usr/bin/env python3
import argparse
import json
from pathlib import Path


STAGE_ID = "0955I_MEMORY_CONTEXT_PACKET_READONLY_APPLY"
SOURCE_STAGE_CHAIN = [
    "0955D_MEMORY_CANDIDATE_EXTRACTOR_READONLY_APPLY",
    "0955E_MEMORY_CANDIDATE_EXTRACTOR_SMOKE",
    "0955F_MEMORY_CANDIDATE_EXTRACTOR_SEAL",
    "0955G_MEMORY_REVIEW_WORKSPACE_PREVIEW_CONTRACT",
    "0955H_MEMORY_CONTEXT_PACKET_MAPPING_CONTRACT",
    STAGE_ID,
]

APPLY_RULES = {
    "accepted_candidate": "eligible_for_context_packet_preview",
    "one_turn_context_candidate": "one_turn_context_packet_candidate",
    "rejected_candidate": "excluded",
    "held_candidate": "excluded_until_review",
    "project_rule_candidate": "excluded_until_separate_gate",
    "draft_candidate": "review_required",
}

LOCKED_FLAGS = {
    "readonly": True,
    "provider_injection_allowed": False,
    "memory_store_write_allowed": False,
    "retrieval_enabled": False,
    "active_memory_created": False,
    "approved_context_preview_created": False,
    "generation_context_injection": False,
    "provider_context_injection": False,
}

POLLUTION_GUARD_FALSE = {
    "sealed_stage_overwrite": False,
    "audit_report_result_manifest_override": False,
    "teacher_preference_above_project_fact": False,
    "historical_memory_over_latest_material": False,
    "rejected_candidate_included": False,
    "held_candidate_auto_promoted": False,
    "project_rule_without_gate": False,
    "active_memory_write_attempt": False,
    "approved_context_preview_creation_attempt": False,
    "provider_context_injection_attempt": False,
    "memory_store_write_attempt": False,
    "retrieval_attempt": False,
}


def load_json(root: Path, rel: str):
    return json.loads((root / rel).read_text(encoding="utf-8"))


def write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def packet_for(candidate: dict, mapping_result: str) -> dict:
    duration = "one_turn" if mapping_result == "one_turn_context_packet_candidate" else "preview_only"
    return {
        "packet_id": "pkt_preview_0955I_" + candidate["memory_id"].replace("mem_", ""),
        "packet_type": mapping_result,
        "source_candidate_ids": [candidate["memory_id"]],
        "source_stage_chain": SOURCE_STAGE_CHAIN,
        "scope": {
            "project": "xiaobei-core",
            "duration": duration,
            "source_candidate_scope": candidate.get("scope", {}),
        },
        "ttl_policy": duration,
        "evidence_refs": candidate.get("evidence_refs", []),
        "priority_policy": {
            "latest_user_material_priority": "highest",
            "project_fact_over_teacher_preference": True,
            "sealed_stage_overwrite_allowed": False,
            "audit_evidence_overwrite_allowed": False,
        },
        "pollution_guard_result": dict(POLLUTION_GUARD_FALSE),
        **LOCKED_FLAGS,
    }


def run(root: Path) -> None:
    legal = load_json(root, "outputs/memory_line_0955D/legal_memory_patch_candidates_0955D.json")
    invalid = load_json(root, "outputs/memory_line_0955D/invalid_forbidden_field_rejection_0955D.json")

    packets = []
    excluded_or_pending = []
    auto_promoted = False

    for candidate in legal.get("candidates", []):
        status = candidate.get("candidate_status")
        mapping_result = APPLY_RULES.get(status, "review_required")
        if status in ("accepted_candidate", "one_turn_context_candidate"):
            packets.append(packet_for(candidate, mapping_result))
        else:
            if status == "draft_candidate":
                auto_promoted = False
            excluded_or_pending.append({
                "memory_id": candidate.get("memory_id"),
                "candidate_status": status,
                "teacher_review_status": candidate.get("teacher_review_status"),
                "mapping_result": mapping_result,
                "not_packetized": True,
                "reason": "review_workspace_decision_required" if status == "draft_candidate" else mapping_result,
                "draft_candidate_auto_promoted": False,
            })

    rejection = invalid.get("rejection", {})
    excluded_or_pending.append({
        "source_fixture_id": rejection.get("source_fixture_id"),
        "candidate_status": rejection.get("candidate_status"),
        "teacher_review_status": rejection.get("teacher_review_status"),
        "mapping_result": "excluded",
        "not_packetized": True,
        "reason": "blocked_by_forbidden_scan",
        "detected_registry_ids": rejection.get("detected_registry_ids", []),
    })

    preview_payload = {
        "stage_id": STAGE_ID,
        "line_id": "0955_MEMORY_LINE_V0",
        "output_type": "readonly_context_packet_preview",
        "source_stage": "0955H_MEMORY_CONTEXT_PACKET_MAPPING_CONTRACT",
        "final_status": "PASS",
        "packet_preview_generated": True,
        "packet_count": len(packets),
        "packets": packets,
        "current_input_caveat": {
            "legal_0955D_candidates_are_all_draft_candidate": all(
                c.get("candidate_status") == "draft_candidate" for c in legal.get("candidates", [])
            ),
            "accepted_candidate_forged": False,
            "draft_candidates_not_auto_promoted": not auto_promoted,
            "empty_packet_preview_is_expected_when_no_accepted_candidates": len(packets) == 0,
        },
        **LOCKED_FLAGS,
        "memory_store_written": False,
        "provider_called": False,
    }

    excluded_payload = {
        "stage_id": STAGE_ID,
        "line_id": "0955_MEMORY_LINE_V0",
        "output_type": "readonly_excluded_or_pending_candidates",
        "excluded_or_pending_count": len(excluded_or_pending),
        "excluded_or_pending": excluded_or_pending,
        "draft_candidates_not_auto_promoted": True,
        "forbidden_rejection_preserved": True,
        **LOCKED_FLAGS,
        "memory_store_written": False,
        "provider_called": False,
    }

    write_json(root / "outputs/memory_line_0955I/readonly_context_packet_preview_0955I.json", preview_payload)
    write_json(root / "outputs/memory_line_0955I/excluded_candidates_0955I.json", excluded_payload)
    print("0955I_READONLY_CONTEXT_PACKET_MAPPER_RUN_OK")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".", help="repository root")
    args = parser.parse_args()
    run(Path(args.root).resolve())


if __name__ == "__main__":
    main()
