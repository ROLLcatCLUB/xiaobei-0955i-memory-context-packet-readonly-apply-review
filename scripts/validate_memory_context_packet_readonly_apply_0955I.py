#!/usr/bin/env python3
import argparse
import json
import py_compile
import subprocess
import sys
import zipfile
from pathlib import Path


STAGE_ID = "0955I_MEMORY_CONTEXT_PACKET_READONLY_APPLY"
MARKER = "ALL_0955I_MEMORY_CONTEXT_PACKET_READONLY_APPLY_CHECKS_OK"

REQUIRED_FILES = [
    "docs/foundation/memory_context_packet_readonly_apply_0955I.md",
    "docs/foundation/memory_context_packet_readonly_apply_0955I.json",
    "scripts/memory_context_packet_readonly_mapper_0955I.py",
    "outputs/memory_line_0955I/readonly_context_packet_preview_0955I.json",
    "outputs/memory_line_0955I/excluded_candidates_0955I.json",
    "docs/audit/memory_context_packet_readonly_apply_0955I_report.md",
    "scripts/validate_memory_context_packet_readonly_apply_0955I.py",
    "docs/audit_packages/memory_context_packet_readonly_apply_0955I_manifest.json",
]

ZIP_PATH = "docs/audit_packages/memory_context_packet_readonly_apply_0955I.zip"

APPLY_RULES = {
    "accepted_candidate": "eligible_for_context_packet_preview",
    "one_turn_context_candidate": "one_turn_context_packet_candidate",
    "rejected_candidate": "excluded",
    "held_candidate": "excluded_until_review",
    "project_rule_candidate": "excluded_until_separate_gate",
    "draft_candidate": "review_required",
}

LOCKED_FALSE_FLAGS = [
    "provider_injection_allowed",
    "memory_store_write_allowed",
    "retrieval_enabled",
    "active_memory_created",
    "approved_context_preview_created",
    "generation_context_injection",
    "provider_context_injection",
]

FALSE_BOUNDARY_FLAGS = [
    "ui_implemented",
    "frontend_modified",
    "backend_modified",
    "runtime_modified",
    "provider_modified",
    "endpoint_created",
    "server_deploy",
    "active_memory_created",
    "approved_context_preview_created",
    "memory_store_written",
    "memory_store_connected",
    "memory_read",
    "memory_write",
    "retrieval_enabled",
    "generation_context_injection",
    "provider_context_injection",
    "provider_called",
    "feishu_read",
    "feishu_writeback",
    "student_data_read",
    "env_secret_read",
    "database_write",
    "formal_scoring",
    "formal_export",
    "automatic_learning_loop",
    "fix_0954H",
]

FORBIDDEN_PATH_PREFIXES = (
    "frontend/",
    "backend/",
    "provider/",
    "memory/",
    "runtime/",
    "endpoint/",
    "server/",
)


def fail(message: str) -> None:
    print(f"0955I_VALIDATION_FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def read_text(root: Path, rel: str) -> str:
    path = root / rel
    if not path.exists():
        fail(f"missing required file: {rel}")
    return path.read_text(encoding="utf-8")


def load_json(root: Path, rel: str):
    path = root / rel
    if not path.exists():
        fail(f"missing required json: {rel}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        fail(f"invalid json {rel}: {exc}")


def assert_required_files(root: Path) -> None:
    for rel in REQUIRED_FILES:
        if not (root / rel).exists():
            fail(f"missing required file: {rel}")


def assert_py_compile(root: Path) -> None:
    for rel in [
        "scripts/memory_context_packet_readonly_mapper_0955I.py",
        "scripts/validate_memory_context_packet_readonly_apply_0955I.py",
    ]:
        try:
            py_compile.compile(str(root / rel), doraise=True)
        except py_compile.PyCompileError as exc:
            fail(f"py_compile failed for {rel}: {exc}")


def assert_mapper_rerun(root: Path) -> None:
    required_inputs = [
        "outputs/memory_line_0955D/legal_memory_patch_candidates_0955D.json",
        "outputs/memory_line_0955D/invalid_forbidden_field_rejection_0955D.json",
    ]
    if not all((root / rel).exists() for rel in required_inputs):
        return
    result = subprocess.run(
        [sys.executable, str(root / "scripts/memory_context_packet_readonly_mapper_0955I.py"), "--root", str(root)],
        cwd=str(root),
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        fail(f"mapper rerun failed: {result.stderr.strip()}")
    if "0955I_READONLY_CONTEXT_PACKET_MAPPER_RUN_OK" not in result.stdout:
        fail("mapper rerun marker missing")


def assert_contract_docs(root: Path) -> None:
    md = read_text(root, "docs/foundation/memory_context_packet_readonly_apply_0955I.md")
    for term in [
        STAGE_ID,
        "final_status: PASS",
        "next_stage: 0955J_MEMORY_LINE_V0_SEAL",
        "next_stage_requires_explicit_decision: false",
        "readonly packet preview generated",
        "draft candidates not auto-promoted",
        "readonly=true",
        "provider_injection_allowed=false",
        "memory_store_write_allowed=false",
        "retrieval_enabled=false",
        "active_memory_created=false",
        "approved_context_preview_created=false",
        "generation_context_injection=false",
        "provider_context_injection=false",
        "ZIP_ENTRY_COUNT=8",
        "manifest_minus_zip=[]",
        "zip_minus_manifest=[]",
    ]:
        if term not in md:
            fail(f"apply md missing term: {term}")
    for state, result in APPLY_RULES.items():
        if state not in md or result not in md:
            fail(f"apply md missing rule: {state}->{result}")

    contract = load_json(root, "docs/foundation/memory_context_packet_readonly_apply_0955I.json")
    if contract.get("stage_id") != STAGE_ID:
        fail("apply json stage_id mismatch")
    if contract.get("final_status") != "PASS":
        fail("apply json final_status mismatch")
    if contract.get("recommended_next_stage") != "0955J_MEMORY_LINE_V0_SEAL":
        fail("apply json next stage mismatch")
    if contract.get("next_stage_requires_explicit_decision") is not False:
        fail("apply json next_stage_requires_explicit_decision must be false")
    if contract.get("apply_rules") != APPLY_RULES:
        fail("apply json rules mismatch")
    caveat = contract.get("current_input_caveat", {})
    if caveat.get("accepted_candidate_forged") is not False:
        fail("accepted_candidate_forged must be false")
    if caveat.get("draft_candidates_recorded_as_review_required") is not True:
        fail("draft candidates must be recorded as review_required")
    locked = contract.get("locked_packet_flags", {})
    if locked.get("readonly") is not True:
        fail("readonly must be true")
    for key in LOCKED_FALSE_FLAGS:
        if locked.get(key) is not False:
            fail(f"locked flag must be false: {key}")
    flags = contract.get("boundary_flags", {})
    if flags.get("readonly_apply") is not True:
        fail("readonly_apply must be true")
    for key in FALSE_BOUNDARY_FLAGS:
        if flags.get(key) is not False:
            fail(f"boundary flag must be false: {key}")


def assert_outputs(root: Path) -> None:
    preview = load_json(root, "outputs/memory_line_0955I/readonly_context_packet_preview_0955I.json")
    excluded = load_json(root, "outputs/memory_line_0955I/excluded_candidates_0955I.json")

    if preview.get("stage_id") != STAGE_ID or excluded.get("stage_id") != STAGE_ID:
        fail("output stage_id mismatch")
    if preview.get("output_type") != "readonly_context_packet_preview":
        fail("preview output_type mismatch")
    if preview.get("packet_preview_generated") is not True:
        fail("readonly packet preview must be generated")
    if preview.get("packet_count") != len(preview.get("packets", [])):
        fail("packet_count mismatch")
    if preview.get("packet_count") != 0:
        fail("current 0955D draft-only input must not produce packets")
    caveat = preview.get("current_input_caveat", {})
    if caveat.get("legal_0955D_candidates_are_all_draft_candidate") is not True:
        fail("draft-only caveat must be true")
    if caveat.get("accepted_candidate_forged") is not False:
        fail("accepted candidate must not be forged")
    if caveat.get("draft_candidates_not_auto_promoted") is not True:
        fail("draft candidates must not auto-promote")

    for payload in [preview, excluded]:
        if payload.get("readonly") is not True:
            fail("output readonly must be true")
        for key in LOCKED_FALSE_FLAGS + ["memory_store_written", "provider_called"]:
            if payload.get(key) is not False:
                fail(f"output flag must be false: {key}")

    entries = excluded.get("excluded_or_pending", [])
    if excluded.get("excluded_or_pending_count") != len(entries):
        fail("excluded_or_pending_count mismatch")
    draft_entries = [item for item in entries if item.get("candidate_status") == "draft_candidate"]
    if len(draft_entries) != 3:
        fail("expected 3 draft candidates in review_required list")
    for item in draft_entries:
        if item.get("mapping_result") != "review_required":
            fail("draft candidate mapping_result must be review_required")
        if item.get("draft_candidate_auto_promoted") is not False:
            fail("draft candidate auto promotion must be false")
        if item.get("not_packetized") is not True:
            fail("draft candidate must be not_packetized")

    blocked = [item for item in entries if item.get("candidate_status") == "blocked_by_forbidden_scan"]
    if len(blocked) != 1:
        fail("expected one forbidden scan rejection")
    required_registry_ids = {"student_name", "feishu_token", "provider_raw_prompt"}
    if set(blocked[0].get("detected_registry_ids", [])) != required_registry_ids:
        fail("forbidden registry ids mismatch")


def assert_report(root: Path) -> None:
    report = read_text(root, "docs/audit/memory_context_packet_readonly_apply_0955I_report.md")
    for term in [
        "final_status: PASS",
        "boundary_status: PASS",
        "next_stage: 0955J_MEMORY_LINE_V0_SEAL",
        "mapper run PASS",
        "readonly packet preview generated",
        "packet_count=0",
        "excluded_or_pending_count=4",
        "draft candidates not auto-promoted",
        "forbidden rejection preserved",
        "provider_injection_allowed=false",
        "memory_store_write_allowed=false",
        "retrieval_enabled=false",
        "active_memory_created=false",
        "approved_context_preview_created=false",
        "provider_context_injection=false",
        MARKER,
    ]:
        if term not in report:
            fail(f"report missing term: {term}")


def assert_manifest_zip(root: Path) -> None:
    manifest = load_json(root, "docs/audit_packages/memory_context_packet_readonly_apply_0955I_manifest.json")
    if manifest.get("stage_id") != STAGE_ID:
        fail("manifest stage_id mismatch")
    if manifest.get("final_status") != "PASS":
        fail("manifest final_status mismatch")
    if manifest.get("recommended_next_stage") != "0955J_MEMORY_LINE_V0_SEAL":
        fail("manifest next stage mismatch")
    if manifest.get("next_stage_requires_explicit_decision") is not False:
        fail("manifest next_stage_requires_explicit_decision must be false")
    if manifest.get("zip_entry_count") != 8:
        fail("manifest zip_entry_count must be 8")
    if manifest.get("zip_entries") != REQUIRED_FILES:
        fail("manifest zip_entries mismatch")
    if manifest.get("manifest_minus_zip") != [] or manifest.get("zip_minus_manifest") != []:
        fail("manifest zip diff fields must be empty")
    if manifest.get("apply_rules") != APPLY_RULES:
        fail("manifest apply rules mismatch")
    summary = manifest.get("output_summary", {})
    if summary.get("readonly_packet_preview_generated") is not True:
        fail("manifest readonly packet preview generated must be true")
    if summary.get("packet_count") != 0:
        fail("manifest packet_count must be 0 for draft-only input")
    if summary.get("excluded_or_pending_count") != 4:
        fail("manifest excluded_or_pending_count must be 4")
    if summary.get("draft_candidates_not_auto_promoted") is not True:
        fail("manifest draft candidates not auto-promoted must be true")

    locked = manifest.get("locked_packet_flags", {})
    if locked.get("readonly") is not True:
        fail("manifest readonly must be true")
    for key in LOCKED_FALSE_FLAGS:
        if locked.get(key) is not False:
            fail(f"manifest locked flag must be false: {key}")

    flags = manifest.get("boundary_summary", {})
    if flags.get("readonly_apply") is not True:
        fail("manifest readonly_apply must be true")
    for key in FALSE_BOUNDARY_FLAGS:
        if flags.get(key) is not False:
            fail(f"manifest boundary flag must be false: {key}")

    zip_path = root / ZIP_PATH
    if not zip_path.exists():
        fail(f"zip missing: {ZIP_PATH}")
    with zipfile.ZipFile(zip_path, "r") as archive:
        names = archive.namelist()
    if len(names) != 8:
        fail(f"ZIP_ENTRY_COUNT expected 8, got {len(names)}")
    if any(name.startswith("/") or "\\" in name or ".." in Path(name).parts for name in names):
        fail("zip contains unclean path")
    for name in names:
        if name.lower().startswith(FORBIDDEN_PATH_PREFIXES):
            fail(f"zip contains forbidden runtime path: {name}")
    manifest_entries = manifest.get("zip_entries", [])
    manifest_minus_zip = sorted(set(manifest_entries) - set(names))
    zip_minus_manifest = sorted(set(names) - set(manifest_entries))
    if manifest_minus_zip:
        fail(f"manifest_minus_zip={manifest_minus_zip}")
    if zip_minus_manifest:
        fail(f"zip_minus_manifest={zip_minus_manifest}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".", help="repository or extracted package root")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    assert_required_files(root)
    assert_py_compile(root)
    assert_mapper_rerun(root)
    assert_contract_docs(root)
    assert_outputs(root)
    assert_report(root)
    assert_manifest_zip(root)
    print(MARKER)


if __name__ == "__main__":
    main()
