# 0955I Memory Context Packet Readonly Apply

## Stage

- stage_id: 0955I_MEMORY_CONTEXT_PACKET_READONLY_APPLY
- line_id: 0955_MEMORY_LINE_V0
- stage_type: readonly_apply
- previous_stage: 0955H_MEMORY_CONTEXT_PACKET_MAPPING_CONTRACT
- previous_status: CONTRACT_PASS
- final_status: PASS
- next_stage: 0955J_MEMORY_LINE_V0_SEAL
- next_stage_requires_explicit_decision: false

## Purpose

0955I applies the 0955H mapping contract to existing readonly memory candidates and writes readonly context packet preview output files.

This stage may generate preview files under `outputs/memory_line_0955I/`. It must not inject provider context, write memory_store, create active_memory, create real approved_context_preview, run retrieval, implement UI, or touch frontend/backend/runtime/provider/memory/endpoint/server code.

## Inputs

- `docs/foundation/memory_review_workspace_preview_contract_0955G.json`
- `docs/foundation/memory_context_packet_mapping_contract_0955H.json`
- `docs/foundation/memory_context_packet_schema_0955H.json`
- `outputs/memory_line_0955D/legal_memory_patch_candidates_0955D.json`
- `outputs/memory_line_0955D/invalid_forbidden_field_rejection_0955D.json`

## Apply Rules

| candidate status | mapping result | output target |
| --- | --- | --- |
| accepted_candidate | eligible_for_context_packet_preview | readonly packet preview candidate |
| one_turn_context_candidate | one_turn_context_packet_candidate | one-turn packet candidate |
| rejected_candidate | excluded | excluded_candidates_0955I.json |
| held_candidate | excluded_until_review | excluded_candidates_0955I.json |
| project_rule_candidate | excluded_until_separate_gate | excluded_candidates_0955I.json |
| draft_candidate | review_required | excluded_candidates_0955I.json |

Current 0955D input contains only draft_candidate legal candidates. 0955I must not forge accepted_candidate. Therefore the readonly packet preview list is allowed to be empty, and the draft candidates must be recorded as review_required / not packetized.

## Output Contract

`readonly_context_packet_preview_0955I.json` must exist and report:

- output_type=readonly_context_packet_preview
- readonly=true
- provider_injection_allowed=false
- memory_store_write_allowed=false
- retrieval_enabled=false
- active_memory_created=false
- approved_context_preview_created=false
- generation_context_injection=false
- provider_context_injection=false
- packets=[] when no accepted or one_turn candidates exist

`excluded_candidates_0955I.json` must exist and report:

- draft candidates as review_required / not packetized
- forbidden-scan rejection as blocked_by_forbidden_scan / excluded
- no auto-promotion from draft_candidate

## Boundary Locks

- readonly=true
- provider_injection_allowed=false
- memory_store_write_allowed=false
- retrieval_enabled=false
- active_memory_created=false
- approved_context_preview_created=false
- generation_context_injection=false
- provider_context_injection=false
- provider_called=false
- memory_store_written=false
- frontend_modified=false
- backend_modified=false
- runtime_modified=false
- provider_modified=false
- endpoint_created=false
- server_deploy=false
- student_data_read=false
- feishu_read=false
- env_secret_read=false
- fix_0954H=false

## Acceptance Markers

- mapper run PASS
- readonly packet preview generated
- draft candidates not auto-promoted
- py_compile PASS
- validator no-arg PASS
- validator --root PASS
- ZIP_ENTRY_COUNT=8
- manifest_minus_zip=[]
- zip_minus_manifest=[]
- final_status=PASS
- next_stage=0955J_MEMORY_LINE_V0_SEAL
- next_stage_requires_explicit_decision=false
