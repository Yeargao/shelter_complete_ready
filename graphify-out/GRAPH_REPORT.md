# Graph Report - shelter-graph-mfx9_cu1  (2026-12-04)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 3744 nodes · 9100 edges · 171 communities (119 shown, 52 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 315 edges (avg confidence: 0.85)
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
- Community 12
- Community 13
- Community 14
- Community 15
- Community 16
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
- Community 34
- Community 35
- Community 36
- Community 37
- Community 38
- Community 39
- Community 40
- Community 41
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
- Community 132
- Community 133
- Community 134
- Community 135
- Community 136
- Community 138
- Community 139
- Community 140
- Community 141
- Community 142
- Community 144
- Community 145
- Community 146
- Community 147
- Community 148
- Community 149
- Community 150
- Community 151
- Community 152
- Community 153
- Community 156
- Community 157
- Community 158
- Community 159
- Community 160

## God Nodes (most connected - your core abstractions)
1. `WeeklyTests` - 149 edges
2. `DraftTests` - 121 edges
3. `mount()` - 103 edges
4. `chat()` - 72 edges
5. `ChatbotBrowserAcceptance` - 58 edges
6. `OwnerBootstrapShadowTest` - 51 edges
7. `V4Tests` - 43 edges
8. `send()` - 43 edges
9. `ResourcePage()` - 41 edges
10. `ControlTests` - 40 edges

## Surprising Connections (you probably didn't know these)
- `recover()` --indirect_call--> `root()`  [INFERRED]
  tests/test_document_sync.py → backend/report_reversal.py
- `scan()` --indirect_call--> `root()`  [INFERRED]
  tests/test_document_sync.py → backend/report_reversal.py
- `call()` --calls--> `HTTPException`  [INFERRED]
  backend/chat_telemetry.py → tests/test_local_schedule_control.py
- `at_root()` --indirect_call--> `root()`  [INFERRED]
  scripts/document_sync.py → backend/report_reversal.py
- `at_root()` --indirect_call--> `root()`  [INFERRED]
  scripts/document_sync.py → backend/report_reversal.py

## Import Cycles
- None detected.

## Communities (171 total, 52 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.04
Nodes (9): migrate(), _active(), record_withdrawal(), inspect(), main(), ArchiveTest, MissingDueDateTests, FunctionRegistryTests (+1 more)

### Community 1 - "Community 1"
Cohesion: 0.06
Nodes (11): load_service(), questionnaire(), RecommendationInput, recommendations(), service(), unavailable(), AggregateProjectionTests, V4Tests (+3 more)

### Community 2 - "Community 2"
Cohesion: 0.08
Nodes (10): turn(), ChatbotBrowserAcceptance, decide(), login(), reports(), send(), save(), assignment() (+2 more)

### Community 3 - "Community 3"
Cohesion: 0.06
Nodes (5): current_edges(), matches(), reachable(), RecoveryTests, V3Tests

### Community 4 - "Community 4"
Cohesion: 0.07
Nodes (51): acknowledge(), active_report(), apply_replay(), apply_withdrawal_replay(), build_preview(), cancel_pending_task(), capture_effects(), check_approval() (+43 more)

### Community 5 - "Community 5"
Cohesion: 0.06
Nodes (41): apply(), bind(), migrate(), plan(), downstream(), fact_review_preview(), migrate(), replay_plan() (+33 more)

### Community 6 - "Community 6"
Cohesion: 0.09
Nodes (10): DiagnosticTest, expected(), OwnerBootstrapShadowTest, commit(), worker(), check(), worker(), rotate() (+2 more)

### Community 7 - "Community 7"
Cohesion: 0.07
Nodes (29): item_column(), item_value(), score_row(), vector(), classify(), cosine(), dog_ocean(), human_ocean() (+21 more)

### Community 8 - "Community 8"
Cohesion: 0.07
Nodes (46): read_chat(), asserted_execution(), choices(), injury_observation(), matching_labels(), model_choice(), SemanticClassification, validate_classification() (+38 more)

### Community 9 - "Community 9"
Cohesion: 0.05
Nodes (51): AmendmentPhotos(), EvidencePhoto(), priorityName, ScheduleColumn, gridTime(), lunchBreak, TouchDrag, TouchSlot (+43 more)

### Community 10 - "Community 10"
Cohesion: 0.06
Nodes (37): python_import_leads(), active_state(), append_only_errors(), audit(), blob(), changes(), check_append_history(), check_reference() (+29 more)

### Community 12 - "Community 12"
Cohesion: 0.10
Nodes (12): backlog_snapshot(), expansion_candidates(), candidate(), ControlTests, daily_limit(), earliest_allows(), eligible(), HTTPException (+4 more)

### Community 13 - "Community 13"
Cohesion: 0.07
Nodes (20): diagnose(), source_evidence(), evaluate(), git(), inventory(), main(), capture(), seed_workbench() (+12 more)

### Community 14 - "Community 14"
Cohesion: 0.08
Nodes (31): App(), links, pageLabel(), staffLinks, aiGuidance(), guidance, LlmUsage(), statusLabels (+23 more)

### Community 15 - "Community 15"
Cohesion: 0.08
Nodes (34): _anchor_error(), _anchor_latest(), _anchor_separate(), _canonical_rotation_signer(), consume_owner_shadow_challenge(), operation(), _hex_digest(), init_owner_rollback_anchor() (+26 more)

### Community 16 - "Community 16"
Cohesion: 0.06
Nodes (3): DraftTests, prepare(), send()

### Community 18 - "Community 18"
Cohesion: 0.09
Nodes (37): evaluate_workflows(), admin_action_preview_state(), admin_action_projection(), admin_action_session(), apply_action(), describe_edit(), draft(), dump() (+29 more)

### Community 19 - "Community 19"
Cohesion: 0.05
Nodes (45): env, if, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group (+37 more)

### Community 20 - "Community 20"
Cohesion: 0.06
Nodes (45): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, SHELTER_AUTH_PASSWORDS, SHELTER_MODEL_MODE, SHELTER_PHOTO_BUCKET (+37 more)

### Community 22 - "Community 22"
Cohesion: 0.13
Nodes (31): ancestor(), cli(), config_payload(), created_seconds(), decide_deployment(), digest(), document_path(), evidence_path() (+23 more)

### Community 23 - "Community 23"
Cohesion: 0.09
Nodes (6): GovernanceTest, candidate(), legacy(), OwnerOperationalPlanTest, tree(), AnnualTests

### Community 24 - "Community 24"
Cohesion: 0.05
Nodes (43): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, GEMINI_API_KEY (+35 more)

### Community 25 - "Community 25"
Cohesion: 0.05
Nodes (43): runs-on, steps, timeout-minutes, BASE, GRAPHIFY_BACKEND, GRAPHIFY_QUERY_LOG_DISABLE, HEAD_BRANCH, PR_NUMBER (+35 more)

### Community 26 - "Community 26"
Cohesion: 0.08
Nodes (20): knowledge_receipt(), knowledge_source_file_hashes(), _encode(), _hash(), migrate(), verify(), compact_indexes(), git() (+12 more)

### Community 27 - "Community 27"
Cohesion: 0.09
Nodes (28): apply_lifecycle_link_batch(), apply_lifecycle_link_repair(), _apply_lifecycle_link_repair(), _batch_decode(), _batch_finish(), _batch_fsync_dir(), _batch_identity(), _batch_load() (+20 more)

### Community 28 - "Community 28"
Cohesion: 0.09
Nodes (14): load_candidate(), compare_parameters(), final_parameters(), normalize_expected(), observed_parameters(), summarize_diagnostics(), drafts(), main() (+6 more)

### Community 29 - "Community 29"
Cohesion: 0.07
Nodes (22): EmployeeEditorDialog(), LeaveEditor(), ScheduleCalendar(), gridOffset(), slotHeight(), taskEnd(), timeGrid(), TouchDragHandle() (+14 more)

### Community 30 - "Community 30"
Cohesion: 0.11
Nodes (8): _workflow_evaluation(), guard_rate(), metric(), pct(), score(), run_case(), Scenario, DialogueTests

### Community 31 - "Community 31"
Cohesion: 0.11
Nodes (30): decode_context(), audit(), candidates(), Handover, ManualTask, migrate(), mount(), ack() (+22 more)

### Community 32 - "Community 32"
Cohesion: 0.08
Nodes (36): photoFile(), consistencyKey, encodePhoto(), ErrorText(), Fold(), message(), PhotoComparison(), QualityPanel() (+28 more)

### Community 33 - "Community 33"
Cohesion: 0.13
Nodes (38): mount(), animal_photos(), as_task(), audit_task(), clock(), compare_animal_photos(), create_task(), current_resource_impact() (+30 more)

### Community 34 - "Community 34"
Cohesion: 0.06
Nodes (38): runs-on, steps, strategy, timeout-minutes, jobs, isolated, paired-analysis, mode (+30 more)

### Community 35 - "Community 35"
Cohesion: 0.09
Nodes (30): dependencies, lucide-react@^0.468.0, react@^18.3.1, react-dom@^18.3.1, react-router-dom@^6.28.0, @tanstack/react-query@^5.59.0, CameraCapture(), close() (+22 more)

### Community 36 - "Community 36"
Cohesion: 0.06
Nodes (37): runs-on, steps, timeout-minutes, GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, jobs, contract (+29 more)

### Community 37 - "Community 37"
Cohesion: 0.08
Nodes (3): WeeklyTests, write(), commit()

### Community 38 - "Community 38"
Cohesion: 0.11
Nodes (18): main(), fingerprint_database(), graph_fixture(), main(), allocate(), build(), describe(), family() (+10 more)

### Community 39 - "Community 39"
Cohesion: 0.12
Nodes (27): add_staff(), AnimalExitInput, AnimalReadmitInput, batch_reassign(), BatchRequest, check_stay_preview(), create_profile(), exit_animal() (+19 more)

### Community 40 - "Community 40"
Cohesion: 0.07
Nodes (9): backend(), new_local_photo_writes(), track(), write(), read(), save(), mount_recovery_routes(), amendment_photo() (+1 more)

### Community 41 - "Community 41"
Cohesion: 0.06
Nodes (35): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, GEMINI_API_KEY (+27 more)

### Community 43 - "Community 43"
Cohesion: 0.12
Nodes (24): next_text(), allowed(), describe_next(), display_label(), next_task(), outcomes(), result_code(), workflow_graph() (+16 more)

### Community 44 - "Community 44"
Cohesion: 0.09
Nodes (3): collect(), guide(), WorkflowDialogueTests

### Community 45 - "Community 45"
Cohesion: 0.10
Nodes (26): PageContext, readChatPageContext(), agentRequest(), AnimalAction, managerQuestions, newId(), origins, ScheduleCard() (+18 more)

### Community 46 - "Community 46"
Cohesion: 0.15
Nodes (12): AttemptLedger, BudgetDenied, load_allocation(), unsigned(), verify_append_only(), authorized(), committed_ledger(), main() (+4 more)

### Community 47 - "Community 47"
Cohesion: 0.21
Nodes (27): validate_candidate_changes(), normalize(), earliest_allows(), applied_baseline_digest(), apply(), build_preview(), check_event_baseline(), daily_limit() (+19 more)

### Community 48 - "Community 48"
Cohesion: 0.07
Nodes (30): runs-on, steps, run, defaults, runs-on, steps, jobs, backend (+22 more)

### Community 49 - "Community 49"
Cohesion: 0.11
Nodes (21): audit(), clip_model(), clip_vector(), cosine(), image_signature(), mount(), manager(), photos() (+13 more)

### Community 50 - "Community 50"
Cohesion: 0.17
Nodes (20): facts(), select(), summary(), observation(), canonical(), config_id(), count_event(), day_key() (+12 more)

### Community 51 - "Community 51"
Cohesion: 0.09
Nodes (27): devDependencies, autoprefixer@^10.4.0, postcss@^8.4.0, tailwindcss@^3.4.0, @types/react@^18.3.0, @types/react-dom@^18.3.0, typescript@^5.6.0, vite@^5.4.0 (+19 more)

### Community 52 - "Community 52"
Cohesion: 0.18
Nodes (9): events(), insert(), ReportHistoryTests, fails(), replay(), signature(), setup(), submit() (+1 more)

### Community 54 - "Community 54"
Cohesion: 0.24
Nodes (19): amend(), bind_origins(), digest(), dump(), exists(), get_row(), key_of(), _last_observation() (+11 more)

### Community 55 - "Community 55"
Cohesion: 0.12
Nodes (16): catalogue(), changed_symbols(), symbols(), visit(), decorative_radius(), dependency_ancestors(), dependency_paths(), is_governance() (+8 more)

### Community 56 - "Community 56"
Cohesion: 0.12
Nodes (4): ask(), preview(), projection(), snapshot()

### Community 57 - "Community 57"
Cohesion: 0.17
Nodes (19): evaluate(), apply_test(), conflict(), context_test(), date_test(), denied(), duplicate(), execute() (+11 more)

### Community 58 - "Community 58"
Cohesion: 0.17
Nodes (18): build_withdrawal_plan(), child_decisions(), child_id(), completed_replay(), dependencies(), independent_clinical_source(), link(), preview_fingerprint() (+10 more)

### Community 59 - "Community 59"
Cohesion: 0.18
Nodes (17): report_date_rule(), report_draft(), cancel_session(), clinical_hash(), confirm(), dump(), live_status(), load() (+9 more)

### Community 60 - "Community 60"
Cohesion: 0.15
Nodes (22): animal(), animal_deworming(), animal_stays(), animal_vaccinations(), AnimalInput, animals(), build_tasks(), connect() (+14 more)

### Community 61 - "Community 61"
Cohesion: 0.08
Nodes (23): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, jobs, replay-fixed-history, name (+15 more)

### Community 62 - "Community 62"
Cohesion: 0.11
Nodes (15): api(), binding(), candidate_runs(), check_job_evidence(), check_runs(), collect(), collect_job_evidence(), inspect_owner_branch_protection() (+7 more)

### Community 63 - "Community 63"
Cohesion: 0.13
Nodes (4): RouteTests, V3HTTPTests, V4HTTPTests, VoidHTTPTests

### Community 64 - "Community 64"
Cohesion: 0.15
Nodes (9): validate(), analyze_animal_photo(), analyze(), analyze_input(), Observation, PhotoAnalysisInput, amendment_note(), empty_note() (+1 more)

### Community 65 - "Community 65"
Cohesion: 0.17
Nodes (20): allocate(), edit_staff(), effective_capacity(), find_slot(), quarter(), quarter_time(), _reassign_in_tx(), resource_totals() (+12 more)

### Community 66 - "Community 66"
Cohesion: 0.14
Nodes (12): handled(), FunctionSpec, IndexedTimeRole, local_comparison(), model_selection(), QueryTimeSelection, record_function(), resolve_function() (+4 more)

### Community 67 - "Community 67"
Cohesion: 0.19
Nodes (14): AmendmentCard(), useChatPageContext(), addDays(), taipeiToday(), displayTaskLabel(), healthGroupTitle, healthTaskLabels, reportText() (+6 more)

### Community 68 - "Community 68"
Cohesion: 0.15
Nodes (4): local_unresolved_tasks(), task_event_scope(), LocalQualityTests, TaskEventScopeTests

### Community 69 - "Community 69"
Cohesion: 0.22
Nodes (12): committed_index_current(), dirty_sources(), eligible(), git(), main(), manifest(), query(), neighbor_order() (+4 more)

### Community 70 - "Community 70"
Cohesion: 0.18
Nodes (13): AnimalForm(), defaults, CarePhotoHistory(), Thumbnail(), AnimalDetail(), healthLabel(), tri(), CarePhoto (+5 more)

### Community 72 - "Community 72"
Cohesion: 0.12
Nodes (5): compare(), strip(), git(), scan(), apply()

### Community 73 - "Community 73"
Cohesion: 0.18
Nodes (8): migrate(), migrate(), from_surgery(), migrate(), SharedMigrationTests, ensure_shift_event_day(), ensure_task_event_id(), migrate_schema()

### Community 74 - "Community 74"
Cohesion: 0.12
Nodes (4): ask(), preview(), now(), preview()

### Community 75 - "Community 75"
Cohesion: 0.20
Nodes (11): _canonical(), _clinical_date(), collect(), _owned(), parse_canonical(), _parts(), query_requests(), _resolve() (+3 more)

### Community 77 - "Community 77"
Cohesion: 0.22
Nodes (10): audit(), metrics(), migrate(), insert(), key(), replay(), scope_column(), scope_expr() (+2 more)

### Community 78 - "Community 78"
Cohesion: 0.19
Nodes (10): adjacentQuarterHourPairs(), DailyTimeline(), fmt(), minutes(), priorityColor(), Props, TimelineTask, TimeColumn (+2 more)

### Community 79 - "Community 79"
Cohesion: 0.13
Nodes (14): compilerOptions, allowImportingTsExtensions, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+6 more)

### Community 81 - "Community 81"
Cohesion: 0.19
Nodes (7): decision_endpoint(), decorate(), call(), decision_trace(), measured(), call(), receipt_ref()

### Community 82 - "Community 82"
Cohesion: 0.15
Nodes (10): auth_guard(), change_task(), month_after(), queue_followup(), reconcile_completed_followups(), refresh_consistency_safely(), staff_assignments(), eligible_slot() (+2 more)

### Community 85 - "Community 85"
Cohesion: 0.19
Nodes (8): ActionInput, AdminActionInput, AdminPreviewInput, AgentInput, advance_turn(), draft_decision(), Phase, transition()

### Community 86 - "Community 86"
Cohesion: 0.24
Nodes (3): main(), apply(), download()

### Community 87 - "Community 87"
Cohesion: 0.29
Nodes (12): steps, steps, AGENT_BACKEND_DIR, steps, steps, env, if, name (+4 more)

### Community 88 - "Community 88"
Cohesion: 0.17
Nodes (12): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, SHELTER_AUTH_PASSWORDS, SHELTER_MODEL_MODE, SHELTER_PHOTO_BUCKET, SHELTER_REQUIRE_OBJECT_STORAGE, VITE_API_URL (+4 more)

### Community 91 - "Community 91"
Cohesion: 0.25
Nodes (5): contextualize(), page_task(), PageContext, answer(), dispatch()

### Community 93 - "Community 93"
Cohesion: 0.25
Nodes (8): empty_leave(), get_leave(), leave_breaks(), leave_by_date(), LeaveInput, overlaps(), write(), save_leave()

### Community 94 - "Community 94"
Cohesion: 0.18
Nodes (11): repetitions, run_real_gemini, workflow_dispatch, default, description, options, type, default (+3 more)

### Community 95 - "Community 95"
Cohesion: 0.18
Nodes (11): with, cache, cache-dependency-path, fetch-depth, if-no-files-found, name, node-version, path (+3 more)

### Community 96 - "Community 96"
Cohesion: 0.18
Nodes (10): if, needs, runs-on, timeout-minutes, jobs, frontend-build, name, permissions (+2 more)

### Community 97 - "Community 97"
Cohesion: 0.18
Nodes (11): tested_sha, on, pull_request, push, workflow_dispatch, branches, branches, default (+3 more)

### Community 98 - "Community 98"
Cohesion: 0.18
Nodes (11): with, cache, cache-dependency-path, fetch-depth, if-no-files-found, name, node-version, path (+3 more)

### Community 100 - "Community 100"
Cohesion: 0.20
Nodes (4): assignment_conflicts(), current_projection(), scoped_walk(), dependency_graph()

### Community 101 - "Community 101"
Cohesion: 0.20
Nodes (9): name, on, pull_request, push, permissions, contents, branches, branches (+1 more)

### Community 102 - "Community 102"
Cohesion: 0.20
Nodes (10): runs-on, run, defaults, runs-on, runs-on, jobs, backend, frontend (+2 more)

### Community 103 - "Community 103"
Cohesion: 0.33
Nodes (10): steps, steps, steps, steps, continue-on-error, if, name, run (+2 more)

### Community 104 - "Community 104"
Cohesion: 0.20
Nodes (9): runs-on, runs-on, timeout-minutes, jobs, budget-contract, dry-run, name, permissions (+1 more)

### Community 105 - "Community 105"
Cohesion: 0.20
Nodes (10): with, if-no-files-found, merge-multiple, name, node-version, path, pattern, persist-credentials (+2 more)

### Community 106 - "Community 106"
Cohesion: 0.20
Nodes (10): with, if-no-files-found, merge-multiple, name, path, pattern, persist-credentials, python-version (+2 more)

### Community 107 - "Community 107"
Cohesion: 0.42
Nodes (6): day_range(), execute(), hours(), overlap(), period_bounds(), staff_metrics()

### Community 108 - "Community 108"
Cohesion: 0.31
Nodes (4): classify(), diagnose(), inventory(), timestamp()

### Community 109 - "Community 109"
Cohesion: 0.36
Nodes (7): AnimalList(), setHealth(), setQ(), setSpecies(), setStay(), setTask(), update()

### Community 110 - "Community 110"
Cohesion: 0.25
Nodes (9): strategy, runs-on, strategy, timeout-minutes, fixed-baselines, commit, rows, fail-fast (+1 more)

### Community 113 - "Community 113"
Cohesion: 0.22
Nodes (8): buildCommand, main, git, deploymentEnabled, installCommand, outputDirectory, rewrites, $schema

### Community 114 - "Community 114"
Cohesion: 0.29
Nodes (3): duration_estimate(), replay(), run_workload()

### Community 115 - "Community 115"
Cohesion: 0.25
Nodes (7): jobs, pilot, name, permissions, contents, runs-on, timeout-minutes

### Community 116 - "Community 116"
Cohesion: 0.25
Nodes (8): CHATBOT_PILOT_REPORT, GEMINI_API_KEY, GOOGLE_API_KEY, LLM_DATA_APPROVED, LLM_ENABLED, LLM_MAX_REQUESTS_PER_DAY, LLM_MAX_REQUESTS_PER_MINUTE, env

### Community 117 - "Community 117"
Cohesion: 0.43
Nodes (8): steps, steps, steps, if, name, run, uses, working-directory

### Community 118 - "Community 118"
Cohesion: 0.25
Nodes (8): plan, base, gate_changed, head, runtime_changed, outputs, runs-on, timeout-minutes

### Community 122 - "Community 122"
Cohesion: 0.29
Nodes (7): cancel-in-progress, group, real-gemini, concurrency, if, runs-on, timeout-minutes

### Community 123 - "Community 123"
Cohesion: 0.29
Nodes (7): on, pull_request, push, workflow_dispatch, branches, branches, paths-ignore

### Community 124 - "Community 124"
Cohesion: 0.29
Nodes (7): mock-workflow, mode, runs-on, strategy, timeout-minutes, fail-fast, matrix

### Community 125 - "Community 125"
Cohesion: 0.29
Nodes (7): on, pull_request, push, workflow_dispatch, branches, branches, paths-ignore

### Community 126 - "Community 126"
Cohesion: 0.43
Nodes (7): steps, steps, steps, id, name, run, uses

### Community 127 - "Community 127"
Cohesion: 0.38
Nodes (3): AmendmentContract, build_test(), test()

### Community 128 - "Community 128"
Cohesion: 0.33
Nodes (3): apply(), die_after(), recover()

### Community 136 - "Community 136"
Cohesion: 0.50
Nodes (5): check_placement(), move(), placement_preview(), placement_task(), placement_version()

### Community 138 - "Community 138"
Cohesion: 0.40
Nodes (5): BEFORE, GH_TOKEN, HEAD, TESTED_SHA, env

### Community 139 - "Community 139"
Cohesion: 0.40
Nodes (5): if, needs, runs-on, timeout-minutes, evidence

### Community 146 - "Community 146"
Cohesion: 0.70
Nodes (4): fault(), files(), fk_connection(), snapshot()

### Community 148 - "Community 148"
Cohesion: 0.50
Nodes (4): authorized_chat_origin(), cancel_chat_preview(), validate_chat_origin(), validate_chat_session_version()

### Community 149 - "Community 149"
Cohesion: 0.50
Nodes (4): AGENT_BACKEND_DIR, CHATBOT_TEST_GEMINI_API_KEY, RESEARCH_REPETITIONS, env

### Community 150 - "Community 150"
Cohesion: 0.50
Nodes (4): needs, runs-on, timeout-minutes, historical-analysis

### Community 151 - "Community 151"
Cohesion: 0.50
Nodes (4): paired-analysis, needs, runs-on, timeout-minutes

### Community 156 - "Community 156"
Cohesion: 0.83
Nodes (3): fault(), files(), snapshot()

## Knowledge Gaps
- **52 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `WeeklyTests` connect `Community 37` to `Community 0`, `Community 129`, `Community 134`, `Community 135`, `Community 11`, `Community 145`, `Community 146`, `Community 21`, `Community 154`, `Community 155`, `Community 156`, `Community 157`, `Community 163`, `Community 164`, `Community 56`, `Community 74`, `Community 90`, `Community 100`, `Community 112`, `Community 114`?**
  _High betweenness centrality (0.104) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `mount()` (e.g. with `PhotoAnalysisInput` and `build_preview()`) actually correct?**
  _`mount()` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.04384546271338724 - nodes in this community are weakly interconnected._
- **Why does `DraftTests` connect `Community 16` to `Community 160`, `Community 130`, `Community 131`, `Community 99`, `Community 8`, `Community 42`, `Community 44`, `Community 17`, `Community 119`, `Community 28`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.05581395348837209 - nodes in this community are weakly interconnected._
- **Why does `ChatbotBrowserAcceptance` connect `Community 2` to `Community 13`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Should `Community 2` be split into smaller, more focused modules?**
  _Cohesion score 0.08421052631578947 - nodes in this community are weakly interconnected._