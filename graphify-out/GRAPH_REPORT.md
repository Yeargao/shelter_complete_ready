# Graph Report - shelter-graph-k2uwv845  (2026-12-04)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 3684 nodes · 8926 edges · 186 communities (128 shown, 58 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 296 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Community 0
- Community 1
- Community 2
- Community 3
- Community 4
- Community 5
- Community 6
- Community 7
- Community 8
- Community 9
- Community 10
- Community 11
- Community 12
- Community 13
- Community 14
- Community 16
- Community 17
- Community 18
- Community 19
- Community 20
- Community 21
- Community 22
- Community 23
- Community 24
- Community 25
- Community 26
- Community 27
- Community 28
- Community 29
- Community 30
- Community 31
- Community 32
- Community 33
- Community 35
- Community 37
- Community 38
- Community 39
- Community 40
- Community 41
- Community 42
- Community 43
- Community 44
- Community 45
- Community 46
- Community 47
- Community 48
- Community 49
- Community 50
- Community 51
- Community 52
- Community 53
- Community 54
- Community 55
- Community 56
- Community 57
- Community 58
- Community 59
- Community 60
- Community 61
- Community 62
- Community 63
- Community 64
- Community 65
- Community 66
- Community 67
- Community 68
- Community 69
- Community 70
- Community 71
- Community 72
- Community 73
- Community 74
- Community 75
- Community 76
- Community 77
- Community 78
- Community 79
- Community 80
- Community 81
- Community 82
- Community 83
- Community 84
- Community 85
- Community 86
- Community 87
- Community 88
- Community 89
- Community 90
- Community 91
- Community 92
- Community 93
- Community 94
- Community 95
- Community 96
- Community 97
- Community 98
- Community 99
- Community 100
- Community 101
- Community 102
- Community 103
- Community 104
- Community 105
- Community 106
- Community 107
- Community 108
- Community 109
- Community 110
- Community 111
- Community 112
- Community 113
- Community 114
- Community 115
- Community 116
- Community 117
- Community 118
- Community 119
- Community 120
- Community 121
- Community 122
- Community 123
- Community 124
- Community 125
- Community 126
- Community 127
- Community 128
- Community 129
- Community 130
- Community 131
- Community 132
- Community 133
- Community 134
- Community 135
- Community 136
- Community 137
- Community 138
- Community 139
- Community 140
- Community 141
- Community 142
- Community 143
- Community 144
- Community 147
- Community 148
- Community 149
- Community 151
- Community 153
- Community 154
- Community 155
- Community 156
- Community 157
- Community 158
- Community 159
- Community 160
- Community 161
- Community 162
- Community 163
- Community 164
- Community 165
- Community 166
- Community 167
- Community 168
- Community 169
- Community 170
- Community 171
- Community 172
- Community 173
- Community 174
- Community 175
- Community 181
- Community 182

## God Nodes (most connected - your core abstractions)
1. `WeeklyTests` - 148 edges
2. `DraftTests` - 121 edges
3. `mount()` - 102 edges
4. `chat()` - 71 edges
5. `ChatbotBrowserAcceptance` - 55 edges
6. `OwnerBootstrapShadowTest` - 51 edges
7. `V4Tests` - 43 edges
8. `send()` - 43 edges
9. `ResourcePage()` - 43 edges
10. `ControlTests` - 40 edges

## Surprising Connections (you probably didn't know these)
- `recover()` --indirect_call--> `root()`  [INFERRED]
  tests/test_document_sync.py → backend/report_reversal.py
- `scan()` --indirect_call--> `root()`  [INFERRED]
  tests/test_document_sync.py → backend/report_reversal.py
- `_workflow_evaluation()` --uses--> `Scenario`  [INFERRED]
  backend/agent_evaluation.py → tests/run_hybrid_scenarios.py
- `call()` --calls--> `HTTPException`  [INFERRED]
  backend/chat_telemetry.py → tests/test_local_schedule_control.py
- `operation()` --indirect_call--> `expected()`  [INFERRED]
  scripts/document_review.py → tests/test_consistency_diagnostic.py

## Import Cycles
- None detected.

## Communities (186 total, 58 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.07
Nodes (20): turn(), ChatbotBrowserAcceptance, decide(), login(), reports(), send(), cleanup(), save() (+12 more)

### Community 1 - "Community 1"
Cohesion: 0.06
Nodes (13): compact_indexes(), git(), main(), module_indexes(), page_hashes(), python_import_leads(), source_leads(), write_json() (+5 more)

### Community 2 - "Community 2"
Cohesion: 0.06
Nodes (4): current_edges(), reachable(), RecoveryTests, V3Tests

### Community 3 - "Community 3"
Cohesion: 0.07
Nodes (45): acknowledge(), active_report(), apply_replay(), apply_withdrawal_replay(), cancel_pending_task(), check_approval(), decide(), dump() (+37 more)

### Community 4 - "Community 4"
Cohesion: 0.05
Nodes (48): AmendmentPhotos(), EvidencePhoto(), priorityName, TouchDrag, TouchSlot, hours(), impactRules, ImpactSummary() (+40 more)

### Community 5 - "Community 5"
Cohesion: 0.11
Nodes (7): OwnerBootstrapShadowTest, commit(), worker(), worker(), rotate(), commit(), commit()

### Community 6 - "Community 6"
Cohesion: 0.08
Nodes (4): AggregateProjectionTests, V4Tests, IndependentDoseTests, ClinicalScopeTests

### Community 7 - "Community 7"
Cohesion: 0.07
Nodes (17): main(), migrate(), inspect(), apply(), download(), diagnose(), source_evidence(), main() (+9 more)

### Community 8 - "Community 8"
Cohesion: 0.11
Nodes (10): candidate(), ControlTests, daily_limit(), earliest_allows(), eligible(), HTTPException, placement(), shift() (+2 more)

### Community 9 - "Community 9"
Cohesion: 0.08
Nodes (32): dependencies, lucide-react@^0.468.0, react@^18.3.1, react-dom@^18.3.1, react-router-dom@^6.28.0, @tanstack/react-query@^5.59.0, App(), links (+24 more)

### Community 10 - "Community 10"
Cohesion: 0.06
Nodes (3): DraftTests, prepare(), send()

### Community 11 - "Community 11"
Cohesion: 0.06
Nodes (3): available(), ask(), ask()

### Community 12 - "Community 12"
Cohesion: 0.07
Nodes (3): preview(), projection(), snapshot()

### Community 13 - "Community 13"
Cohesion: 0.09
Nodes (39): evaluate(), apply_test(), conflict(), context_test(), date_test(), denied(), duplicate(), execute() (+31 more)

### Community 14 - "Community 14"
Cohesion: 0.08
Nodes (29): note_conflicts(), notes_approved(), facts(), select(), summary(), migrate(), observation(), canonical() (+21 more)

### Community 16 - "Community 16"
Cohesion: 0.08
Nodes (37): asserted_execution(), choices(), injury_observation(), matching_labels(), model_choice(), next_text(), SemanticClassification, validate_classification() (+29 more)

### Community 17 - "Community 17"
Cohesion: 0.08
Nodes (26): read_chat(), resolve(), knowledge_receipt(), knowledge_source_file_hashes(), schedule_options(), dates(), decode_context(), encode_context() (+18 more)

### Community 18 - "Community 18"
Cohesion: 0.05
Nodes (45): env, if, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group (+37 more)

### Community 19 - "Community 19"
Cohesion: 0.06
Nodes (45): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, SHELTER_AUTH_PASSWORDS, SHELTER_MODEL_MODE, SHELTER_PHOTO_BUCKET (+37 more)

### Community 20 - "Community 20"
Cohesion: 0.13
Nodes (31): ancestor(), cli(), config_payload(), created_seconds(), decide_deployment(), digest(), document_path(), evidence_path() (+23 more)

### Community 21 - "Community 21"
Cohesion: 0.09
Nodes (6): GovernanceTest, candidate(), legacy(), OwnerOperationalPlanTest, tree(), AnnualTests

### Community 22 - "Community 22"
Cohesion: 0.05
Nodes (43): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, GEMINI_API_KEY (+35 more)

### Community 23 - "Community 23"
Cohesion: 0.05
Nodes (43): runs-on, steps, timeout-minutes, BASE, GRAPHIFY_BACKEND, GRAPHIFY_QUERY_LOG_DISABLE, HEAD_BRANCH, PR_NUMBER (+35 more)

### Community 24 - "Community 24"
Cohesion: 0.08
Nodes (38): photoFile(), consistencyKey, ConsistencySync(), encodePhoto(), ErrorText(), Fold(), message(), PhotoComparison() (+30 more)

### Community 25 - "Community 25"
Cohesion: 0.11
Nodes (31): audit(), candidates(), Check, Command, Handover, ManualTask, migrate(), mount() (+23 more)

### Community 27 - "Community 27"
Cohesion: 0.06
Nodes (38): runs-on, steps, strategy, timeout-minutes, jobs, isolated, paired-analysis, mode (+30 more)

### Community 28 - "Community 28"
Cohesion: 0.06
Nodes (37): runs-on, steps, timeout-minutes, GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, jobs, contract (+29 more)

### Community 29 - "Community 29"
Cohesion: 0.13
Nodes (25): apply_lifecycle_link_batch(), apply_lifecycle_link_repair(), _apply_lifecycle_link_repair(), _batch_decode(), _batch_finish(), _batch_fsync_dir(), _batch_identity(), _batch_load() (+17 more)

### Community 30 - "Community 30"
Cohesion: 0.08
Nodes (9): apply(), _active(), record_dependency(), record_submission(), record_withdrawal(), bind(), V3HTTPTests, V4HTTPTests (+1 more)

### Community 31 - "Community 31"
Cohesion: 0.12
Nodes (34): read(), amendment_photo(), mount(), animal_photos(), audit_task(), authorized_chat_origin(), cancel_chat_preview(), compare_animal_photos() (+26 more)

### Community 32 - "Community 32"
Cohesion: 0.06
Nodes (35): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, GEMINI_API_KEY (+27 more)

### Community 33 - "Community 33"
Cohesion: 0.15
Nodes (26): backlog_snapshot(), candidate_conflicts(), current_conflicts(), validate_candidate_changes(), earliest_allows(), applied_baseline_digest(), apply(), build_preview() (+18 more)

### Community 35 - "Community 35"
Cohesion: 0.14
Nodes (22): AmendmentCard(), useChatPageContext(), ScheduleCalendar(), gridOffset(), slotHeight(), ScheduleColumn, addDays(), gridTime() (+14 more)

### Community 37 - "Community 37"
Cohesion: 0.07
Nodes (6): new_local_photo_writes(), track(), write(), mount_recovery_routes(), submit_amendment(), report()

### Community 38 - "Community 38"
Cohesion: 0.08
Nodes (16): LeaveEditor(), taskEnd(), timeGrid(), ResourcePage(), cancelSettings(), changeTab(), choose(), drop() (+8 more)

### Community 39 - "Community 39"
Cohesion: 0.09
Nodes (3): collect(), guide(), WorkflowDialogueTests

### Community 40 - "Community 40"
Cohesion: 0.15
Nodes (12): AttemptLedger, BudgetDenied, load_allocation(), unsigned(), verify_append_only(), authorized(), committed_ledger(), main() (+4 more)

### Community 41 - "Community 41"
Cohesion: 0.10
Nodes (26): PageContext, readChatPageContext(), agentRequest(), AnimalAction, managerQuestions, newId(), origins, ScheduleCard() (+18 more)

### Community 42 - "Community 42"
Cohesion: 0.12
Nodes (23): evaluate_workflows(), explicit_report_task_ids(), mount(), cancel_reports(), chat(), extension_version(), handled(), checked_session_version() (+15 more)

### Community 43 - "Community 43"
Cohesion: 0.12
Nodes (20): plan(), downstream(), fact(), protection(), _active_sources(), evaluate(), migrate(), set_groups() (+12 more)

### Community 44 - "Community 44"
Cohesion: 0.11
Nodes (22): allowed(), describe_next(), next_task(), outcomes(), report_date_rule(), result_code(), workflow_graph(), edge() (+14 more)

### Community 45 - "Community 45"
Cohesion: 0.07
Nodes (30): runs-on, steps, run, defaults, runs-on, steps, jobs, backend (+22 more)

### Community 46 - "Community 46"
Cohesion: 0.17
Nodes (9): events(), insert(), ReportHistoryTests, fails(), replay(), signature(), setup(), submit() (+1 more)

### Community 47 - "Community 47"
Cohesion: 0.09
Nodes (14): validate(), add(), rule_finding(), expansion_candidates(), analyze(), analyze_input(), Observation, PhotoAnalysisInput (+6 more)

### Community 48 - "Community 48"
Cohesion: 0.21
Nodes (19): amend(), bind_origins(), digest(), dump(), exists(), get_row(), key_of(), _last_observation() (+11 more)

### Community 49 - "Community 49"
Cohesion: 0.13
Nodes (13): load_candidate(), compare_parameters(), final_parameters(), normalize_expected(), observed_parameters(), summarize_diagnostics(), drafts(), main() (+5 more)

### Community 50 - "Community 50"
Cohesion: 0.09
Nodes (27): devDependencies, autoprefixer@^10.4.0, postcss@^8.4.0, tailwindcss@^3.4.0, @types/react@^18.3.0, @types/react-dom@^18.3.0, typescript@^5.6.0, vite@^5.4.0 (+19 more)

### Community 51 - "Community 51"
Cohesion: 0.14
Nodes (19): AnimalExitInput, AnimalReadmitInput, auth_guard(), check_stay_preview(), exit_animal(), exit_in_transaction(), exit_preview(), login() (+11 more)

### Community 52 - "Community 52"
Cohesion: 0.13
Nodes (24): analyze_animal_photo(), animal(), animal_deworming(), animal_stays(), animal_vaccinations(), animals(), build_tasks(), connect() (+16 more)

### Community 53 - "Community 53"
Cohesion: 0.16
Nodes (26): empty_leave(), get_leave(), leave_breaks(), leave_by_date(), normalize(), overlaps(), write(), as_task() (+18 more)

### Community 54 - "Community 54"
Cohesion: 0.14
Nodes (4): main(), resolve_schema(), validate_endpoints(), DialogueTests

### Community 55 - "Community 55"
Cohesion: 0.14
Nodes (18): build_preview(), withdrawal_replay(), build_withdrawal_plan(), child_decisions(), completed_replay(), dependencies(), independent_clinical_source(), link() (+10 more)

### Community 56 - "Community 56"
Cohesion: 0.12
Nodes (19): CameraCapture(), close(), select(), startCamera(), stopTracks(), takePhoto(), cameraError(), preparePhoto() (+11 more)

### Community 57 - "Community 57"
Cohesion: 0.15
Nodes (14): allocate(), build(), describe(), family(), validate(), execute(), main(), run_new() (+6 more)

### Community 58 - "Community 58"
Cohesion: 0.10
Nodes (18): active_state(), append_only_errors(), audit(), blob(), check_append_history(), check_reference(), git(), lifecycle_changed_blob_layers() (+10 more)

### Community 59 - "Community 59"
Cohesion: 0.11
Nodes (19): migrate(), migrate(), migrate(), migrate(), migrate(), audit(), metrics(), migrate() (+11 more)

### Community 60 - "Community 60"
Cohesion: 0.08
Nodes (23): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, jobs, replay-fixed-history, name (+15 more)

### Community 61 - "Community 61"
Cohesion: 0.18
Nodes (5): fingerprint_database(), graph_fixture(), main(), run_case(), Scenario

### Community 62 - "Community 62"
Cohesion: 0.15
Nodes (16): catalogue(), changed_symbols(), symbols(), visit(), decorative_radius(), dependency_ancestors(), dependency_paths(), graph_integrity() (+8 more)

### Community 63 - "Community 63"
Cohesion: 0.15
Nodes (16): audit(), clip_model(), clip_vector(), cosine(), image_signature(), mount(), manager(), photos() (+8 more)

### Community 64 - "Community 64"
Cohesion: 0.18
Nodes (10): acceptance_snapshot(), classifications(), clustered_interval(), compare(), reduction(), summarize(), timings(), validated_index() (+2 more)

### Community 65 - "Community 65"
Cohesion: 0.17
Nodes (15): bind(), capture_effects(), replay_plan(), _availability(), _current(), _exists(), expand(), _instance() (+7 more)

### Community 66 - "Community 66"
Cohesion: 0.18
Nodes (14): api(), binding(), candidate_runs(), check_job_evidence(), check_runs(), collect(), collect_job_evidence(), job_contract() (+6 more)

### Community 67 - "Community 67"
Cohesion: 0.21
Nodes (15): report_draft(), clinical_hash(), confirm(), dump(), live_status(), load(), now(), Payload (+7 more)

### Community 68 - "Community 68"
Cohesion: 0.19
Nodes (13): graph_impacts(), committed_index_current(), dirty_sources(), eligible(), git(), main(), manifest(), query() (+5 more)

### Community 69 - "Community 69"
Cohesion: 0.18
Nodes (18): add_staff(), allocate(), edit_staff(), effective_capacity(), find_slot(), quarter(), quarter_time(), _reassign_in_tx() (+10 more)

### Community 70 - "Community 70"
Cohesion: 0.17
Nodes (9): evaluate(), git(), inventory(), main(), compare(), main(), ratio(), run() (+1 more)

### Community 71 - "Community 71"
Cohesion: 0.15
Nodes (4): local_unresolved_tasks(), task_event_scope(), LocalQualityTests, TaskEventScopeTests

### Community 72 - "Community 72"
Cohesion: 0.17
Nodes (14): AnimalForm(), defaults, CarePhotoHistory(), Thumbnail(), AnimalDetail(), healthLabel(), tri(), CarePhoto (+6 more)

### Community 73 - "Community 73"
Cohesion: 0.20
Nodes (13): _anchor_error(), _anchor_latest(), consume_owner_shadow_challenge(), _hex_digest(), owner_anchor_revoke_signer(), _owner_state(), _owner_transaction(), revoke_owner_scope_receipt() (+5 more)

### Community 77 - "Community 77"
Cohesion: 0.12
Nodes (4): ask(), preview(), now(), preview()

### Community 78 - "Community 78"
Cohesion: 0.20
Nodes (11): _canonical(), _clinical_date(), collect(), _owned(), parse_canonical(), _parts(), query_requests(), _resolve() (+3 more)

### Community 79 - "Community 79"
Cohesion: 0.16
Nodes (11): changes(), digest(), duplicate_groups(), evaluate(), inbound_paths(), lifecycle_candidates(), ordinary(), lifecycle_source_leads() (+3 more)

### Community 81 - "Community 81"
Cohesion: 0.17
Nodes (4): backend(), save(), compare(), incomplete_inventory()

### Community 82 - "Community 82"
Cohesion: 0.19
Nodes (10): adjacentQuarterHourPairs(), DailyTimeline(), fmt(), minutes(), priorityColor(), Props, TimelineTask, TimeColumn (+2 more)

### Community 83 - "Community 83"
Cohesion: 0.13
Nodes (14): compilerOptions, allowImportingTsExtensions, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+6 more)

### Community 85 - "Community 85"
Cohesion: 0.20
Nodes (5): page_task(), answer(), dispatch(), amendment_note(), empty_note()

### Community 86 - "Community 86"
Cohesion: 0.19
Nodes (7): decision_endpoint(), decorate(), call(), decision_trace(), measured(), call(), receipt_ref()

### Community 90 - "Community 90"
Cohesion: 0.21
Nodes (7): fixture(), _workflow_evaluation(), guard_rate(), metric(), pct(), score(), SemanticClassificationTests

### Community 92 - "Community 92"
Cohesion: 0.21
Nodes (10): AnimalInput, batch_reassign(), BatchRequest, create_animal(), create_profile(), ProfileInput, reassign_task(), ReassignRequest (+2 more)

### Community 93 - "Community 93"
Cohesion: 0.21
Nodes (5): classify(), diagnose(), inventory(), timestamp(), outcome()

### Community 94 - "Community 94"
Cohesion: 0.29
Nodes (12): steps, steps, AGENT_BACKEND_DIR, steps, steps, env, if, name (+4 more)

### Community 95 - "Community 95"
Cohesion: 0.17
Nodes (12): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, SHELTER_AUTH_PASSWORDS, SHELTER_MODEL_MODE, SHELTER_PHOTO_BUCKET, SHELTER_REQUIRE_OBJECT_STORAGE, VITE_API_URL (+4 more)

### Community 100 - "Community 100"
Cohesion: 0.18
Nodes (11): repetitions, run_real_gemini, workflow_dispatch, default, description, options, type, default (+3 more)

### Community 101 - "Community 101"
Cohesion: 0.18
Nodes (11): with, cache, cache-dependency-path, fetch-depth, if-no-files-found, name, node-version, path (+3 more)

### Community 102 - "Community 102"
Cohesion: 0.18
Nodes (10): if, needs, runs-on, timeout-minutes, jobs, frontend-build, name, permissions (+2 more)

### Community 103 - "Community 103"
Cohesion: 0.18
Nodes (11): tested_sha, on, pull_request, push, workflow_dispatch, branches, branches, default (+3 more)

### Community 104 - "Community 104"
Cohesion: 0.18
Nodes (11): with, cache, cache-dependency-path, fetch-depth, if-no-files-found, name, node-version, path (+3 more)

### Community 105 - "Community 105"
Cohesion: 0.22
Nodes (7): _anchor_separate(), init_owner_rollback_anchor(), owner_ledger_digest(), owner_recovery_inspection(), inspect_ledger(), open_snapshot(), _owner_store_path()

### Community 108 - "Community 108"
Cohesion: 0.20
Nodes (9): name, on, pull_request, push, permissions, contents, branches, branches (+1 more)

### Community 109 - "Community 109"
Cohesion: 0.20
Nodes (10): runs-on, run, defaults, runs-on, runs-on, jobs, backend, frontend (+2 more)

### Community 110 - "Community 110"
Cohesion: 0.33
Nodes (10): steps, steps, steps, steps, continue-on-error, if, name, run (+2 more)

### Community 111 - "Community 111"
Cohesion: 0.20
Nodes (9): runs-on, runs-on, timeout-minutes, jobs, budget-contract, dry-run, name, permissions (+1 more)

### Community 112 - "Community 112"
Cohesion: 0.20
Nodes (10): with, if-no-files-found, merge-multiple, name, node-version, path, pattern, persist-credentials (+2 more)

### Community 113 - "Community 113"
Cohesion: 0.20
Nodes (10): with, if-no-files-found, merge-multiple, name, path, pattern, persist-credentials, python-version (+2 more)

### Community 114 - "Community 114"
Cohesion: 0.42
Nodes (6): day_range(), execute(), hours(), overlap(), period_bounds(), staff_metrics()

### Community 115 - "Community 115"
Cohesion: 0.36
Nodes (7): AnimalList(), setHealth(), setQ(), setSpecies(), setStay(), setTask(), update()

### Community 116 - "Community 116"
Cohesion: 0.25
Nodes (9): strategy, runs-on, strategy, timeout-minutes, fixed-baselines, commit, rows, fail-fast (+1 more)

### Community 117 - "Community 117"
Cohesion: 0.31
Nodes (7): operation(), issue_owner_shadow_challenge(), operation(), owner_bootstrap_message(), owner_payload_errors(), _owner_scope_snapshot(), _owner_target_allowed()

### Community 118 - "Community 118"
Cohesion: 0.22
Nodes (3): DiagnosticTest, expected(), check()

### Community 121 - "Community 121"
Cohesion: 0.22
Nodes (8): buildCommand, main, git, deploymentEnabled, installCommand, outputDirectory, rewrites, $schema

### Community 122 - "Community 122"
Cohesion: 0.39
Nodes (4): advance_turn(), draft_decision(), Phase, transition()

### Community 123 - "Community 123"
Cohesion: 0.29
Nodes (3): duration_estimate(), replay(), run_workload()

### Community 124 - "Community 124"
Cohesion: 0.36
Nodes (5): TouchDragHandle(), clear(), finish(), highlight(), locate()

### Community 125 - "Community 125"
Cohesion: 0.25
Nodes (7): jobs, pilot, name, permissions, contents, runs-on, timeout-minutes

### Community 126 - "Community 126"
Cohesion: 0.25
Nodes (8): CHATBOT_PILOT_REPORT, GEMINI_API_KEY, GOOGLE_API_KEY, LLM_DATA_APPROVED, LLM_ENABLED, LLM_MAX_REQUESTS_PER_DAY, LLM_MAX_REQUESTS_PER_MINUTE, env

### Community 127 - "Community 127"
Cohesion: 0.43
Nodes (8): steps, steps, steps, if, name, run, uses, working-directory

### Community 128 - "Community 128"
Cohesion: 0.25
Nodes (8): plan, base, gate_changed, head, runtime_changed, outputs, runs-on, timeout-minutes

### Community 129 - "Community 129"
Cohesion: 0.29
Nodes (4): lifecycle_link_repair_preview(), at_root(), local_links(), relative_link_targets()

### Community 133 - "Community 133"
Cohesion: 0.43
Nodes (4): _encode(), _hash(), migrate(), verify()

### Community 134 - "Community 134"
Cohesion: 0.33
Nodes (6): resource_totals(), ResourceRequest, resources(), _resources_locked(), schedule_fixed(), staff_for_day()

### Community 136 - "Community 136"
Cohesion: 0.29
Nodes (7): cancel-in-progress, group, real-gemini, concurrency, if, runs-on, timeout-minutes

### Community 137 - "Community 137"
Cohesion: 0.29
Nodes (7): on, pull_request, push, workflow_dispatch, branches, branches, paths-ignore

### Community 138 - "Community 138"
Cohesion: 0.29
Nodes (7): mock-workflow, mode, runs-on, strategy, timeout-minutes, fail-fast, matrix

### Community 139 - "Community 139"
Cohesion: 0.29
Nodes (7): on, pull_request, push, workflow_dispatch, branches, branches, paths-ignore

### Community 140 - "Community 140"
Cohesion: 0.43
Nodes (7): steps, steps, steps, id, name, run, uses

### Community 142 - "Community 142"
Cohesion: 0.33
Nodes (4): lifecycle_candidate_pairs(), lifecycle_review_plan(), lifecycle_review_request(), run_lifecycle_review_adapter()

### Community 143 - "Community 143"
Cohesion: 0.38
Nodes (3): AmendmentContract, build_test(), test()

### Community 144 - "Community 144"
Cohesion: 0.33
Nodes (3): apply(), die_after(), recover()

### Community 151 - "Community 151"
Cohesion: 0.40
Nodes (4): change_task(), month_after(), queue_followup(), TaskChange

### Community 153 - "Community 153"
Cohesion: 0.40
Nodes (5): BEFORE, GH_TOKEN, HEAD, TESTED_SHA, env

### Community 154 - "Community 154"
Cohesion: 0.40
Nodes (5): if, needs, runs-on, timeout-minutes, evidence

### Community 160 - "Community 160"
Cohesion: 0.70
Nodes (4): fault(), files(), fk_connection(), snapshot()

### Community 161 - "Community 161"
Cohesion: 0.50
Nodes (4): AGENT_BACKEND_DIR, CHATBOT_TEST_GEMINI_API_KEY, RESEARCH_REPETITIONS, env

### Community 162 - "Community 162"
Cohesion: 0.50
Nodes (4): needs, runs-on, timeout-minutes, historical-analysis

### Community 163 - "Community 163"
Cohesion: 0.50
Nodes (4): paired-analysis, needs, runs-on, timeout-minutes

### Community 165 - "Community 165"
Cohesion: 0.50
Nodes (3): _owner_attestation_errors(), owner_bootstrap_errors(), owner_scope_errors()

### Community 171 - "Community 171"
Cohesion: 0.83
Nodes (3): fault(), files(), snapshot()

## Knowledge Gaps
- **58 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `WeeklyTests` connect `Community 26` to `Community 1`, `Community 11`, `Community 12`, `Community 17`, `Community 149`, `Community 150`, `Community 158`, `Community 159`, `Community 160`, `Community 36`, `Community 170`, `Community 171`, `Community 172`, `Community 47`, `Community 77`, `Community 93`, `Community 98`, `Community 120`, `Community 123`?**
  _High betweenness centrality (0.084) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `mount()` (e.g. with `PhotoAnalysisInput` and `build_preview()`) actually correct?**
  _`mount()` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.06869820903501737 - nodes in this community are weakly interconnected._
- **Why does `DraftTests` connect `Community 10` to `Community 34`, `Community 131`, `Community 39`, `Community 106`, `Community 174`, `Community 15`, `Community 145`, `Community 17`, `Community 146`, `Community 49`, `Community 87`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.06025039123630673 - nodes in this community are weakly interconnected._
- **Why does `mount()` connect `Community 31` to `Community 33`, `Community 99`, `Community 37`, `Community 71`, `Community 42`, `Community 14`, `Community 47`, `Community 16`, `Community 51`, `Community 53`, `Community 86`, `Community 25`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Should `Community 2` be split into smaller, more focused modules?**
  _Cohesion score 0.05924978687127025 - nodes in this community are weakly interconnected._