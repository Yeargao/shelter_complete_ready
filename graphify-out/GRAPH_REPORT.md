# Graph Report - shelter-graph-p5zs8ipl  (2026-12-04)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 3382 nodes · 8112 edges · 152 communities (105 shown, 47 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 212 edges (avg confidence: 0.85)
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
- Community 14
- Community 15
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
- Community 34
- Community 35
- Community 36
- Community 37
- Community 38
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
- Community 120
- Community 121
- Community 122
- Community 123
- Community 124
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
- Community 139
- Community 140
- Community 141
- Community 144

## God Nodes (most connected - your core abstractions)
1. `WeeklyTests` - 133 edges
2. `DraftTests` - 121 edges
3. `mount()` - 90 edges
4. `chat()` - 71 edges
5. `ChatbotBrowserAcceptance` - 55 edges
6. `OwnerBootstrapShadowTest` - 51 edges
7. `V4Tests` - 43 edges
8. `send()` - 43 edges
9. `ResourcePage()` - 37 edges
10. `RecoveryTests` - 34 edges

## Surprising Connections (you probably didn't know these)
- `_workflow_evaluation()` --uses--> `Scenario`  [INFERRED]
  backend/agent_evaluation.py → tests/run_hybrid_scenarios.py
- `outcome()` --calls--> `classify()`  [INFERRED]
  tests/test_weekly_schedule.py → backend/tools/inspect_duration_evidence.py
- `_workflow_evaluation()` --calls--> `run_new()`  [INFERRED]
  backend/agent_evaluation.py → tests/run_amendment_workflows.py
- `submit()` --indirect_call--> `move()`  [INFERRED]
  tests/test_weekly_schedule.py → backend/weekly_schedule.py
- `ask_single()` --indirect_call--> `legacy()`  [INFERRED]
  backend/shelter_chat.py → tests/test_document_governance.py

## Import Cycles
- None detected.

## Communities (152 total, 47 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.06
Nodes (78): add_staff(), allocate(), analyze_animal_photo(), animal(), animal_deworming(), animal_stays(), animal_vaccinations(), AnimalExitInput (+70 more)

### Community 1 - "Community 1"
Cohesion: 0.06
Nodes (6): backend(), save(), ArchiveTest, MissingDueDateTests, DemoRosterTest, Monday

### Community 2 - "Community 2"
Cohesion: 0.09
Nodes (9): turn(), ChatbotBrowserAcceptance, decide(), login(), reports(), send(), assignment(), skills() (+1 more)

### Community 3 - "Community 3"
Cohesion: 0.09
Nodes (10): DiagnosticTest, expected(), OwnerBootstrapShadowTest, commit(), worker(), check(), worker(), rotate() (+2 more)

### Community 4 - "Community 4"
Cohesion: 0.06
Nodes (42): evaluate_workflows(), ActionInput, admin_action_preview_state(), admin_action_projection(), admin_action_session(), AdminActionInput, AdminPreviewInput, AgentInput (+34 more)

### Community 5 - "Community 5"
Cohesion: 0.07
Nodes (35): knowledge_receipt(), knowledge_source_file_hashes(), compact_indexes(), git(), main(), module_indexes(), page_hashes(), python_import_leads() (+27 more)

### Community 6 - "Community 6"
Cohesion: 0.05
Nodes (29): adjacentQuarterHourPairs(), DailyTimeline(), fmt(), minutes(), priorityColor(), Props, TimelineTask, DragControls (+21 more)

### Community 7 - "Community 7"
Cohesion: 0.08
Nodes (4): AggregateProjectionTests, V4Tests, IndependentDoseTests, ClinicalScopeTests

### Community 9 - "Community 9"
Cohesion: 0.11
Nodes (52): mount(), animal_photos(), apply(), as_task(), audit_task(), authorized_chat_origin(), build_preview(), cancel_chat_preview() (+44 more)

### Community 10 - "Community 10"
Cohesion: 0.07
Nodes (18): main(), migrate(), inspect(), apply(), download(), diagnose(), source_evidence(), classify() (+10 more)

### Community 11 - "Community 11"
Cohesion: 0.09
Nodes (19): fingerprint_database(), graph_fixture(), main(), allocate(), build(), describe(), family(), validate() (+11 more)

### Community 12 - "Community 12"
Cohesion: 0.06
Nodes (3): DraftTests, prepare(), send()

### Community 14 - "Community 14"
Cohesion: 0.06
Nodes (41): AmendmentPhotos(), EvidencePhoto(), hours(), impactRules, ImpactSummary(), SettingInput, SettingPreview, skills (+33 more)

### Community 15 - "Community 15"
Cohesion: 0.09
Nodes (33): read_chat(), result_title(), resolve(), blocked(), dates(), encode_context(), followup(), has() (+25 more)

### Community 16 - "Community 16"
Cohesion: 0.05
Nodes (45): env, if, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group (+37 more)

### Community 17 - "Community 17"
Cohesion: 0.06
Nodes (45): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, SHELTER_AUTH_PASSWORDS, SHELTER_MODEL_MODE, SHELTER_PHOTO_BUCKET (+37 more)

### Community 18 - "Community 18"
Cohesion: 0.13
Nodes (31): ancestor(), cli(), config_payload(), created_seconds(), decide_deployment(), digest(), document_path(), evidence_path() (+23 more)

### Community 19 - "Community 19"
Cohesion: 0.09
Nodes (6): GovernanceTest, candidate(), legacy(), OwnerOperationalPlanTest, tree(), AnnualTests

### Community 20 - "Community 20"
Cohesion: 0.05
Nodes (43): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, GEMINI_API_KEY (+35 more)

### Community 21 - "Community 21"
Cohesion: 0.05
Nodes (43): runs-on, steps, timeout-minutes, BASE, GRAPHIFY_BACKEND, GRAPHIFY_QUERY_LOG_DISABLE, HEAD_BRANCH, PR_NUMBER (+35 more)

### Community 22 - "Community 22"
Cohesion: 0.09
Nodes (16): evaluate(), git(), inventory(), main(), capture(), seed_workbench(), compare(), incomplete_inventory() (+8 more)

### Community 23 - "Community 23"
Cohesion: 0.07
Nodes (38): photoFile(), consistencyKey, ConsistencySync(), encodePhoto(), ErrorText(), Fold(), message(), PhotoComparison() (+30 more)

### Community 24 - "Community 24"
Cohesion: 0.11
Nodes (21): facts(), select(), summary(), observation(), canonical(), config_id(), count_event(), day_key() (+13 more)

### Community 25 - "Community 25"
Cohesion: 0.08
Nodes (28): asserted_execution(), choices(), injury_observation(), matching_labels(), model_choice(), next_text(), SemanticClassification, validate_classification() (+20 more)

### Community 26 - "Community 26"
Cohesion: 0.11
Nodes (30): decode_context(), audit(), candidates(), Handover, ManualTask, migrate(), mount(), ack() (+22 more)

### Community 27 - "Community 27"
Cohesion: 0.10
Nodes (24): bind(), plan(), downstream(), _availability(), _current(), _exists(), expand(), _instance() (+16 more)

### Community 28 - "Community 28"
Cohesion: 0.09
Nodes (24): api(), binding(), candidate_runs(), _canonical_rotation_signer(), check_job_evidence(), check_runs(), collect(), collect_job_evidence() (+16 more)

### Community 29 - "Community 29"
Cohesion: 0.07
Nodes (11): apply(), _active(), record_dependency(), record_submission(), record_withdrawal(), bind(), bind_edge(), bind_report() (+3 more)

### Community 30 - "Community 30"
Cohesion: 0.06
Nodes (38): runs-on, steps, strategy, timeout-minutes, jobs, isolated, paired-analysis, mode (+30 more)

### Community 31 - "Community 31"
Cohesion: 0.11
Nodes (31): fact(), field_snapshot(), acknowledge_amendment_notice(), amendment_notices(), add(), apply(), _apply(), reconcile() (+23 more)

### Community 32 - "Community 32"
Cohesion: 0.06
Nodes (37): runs-on, steps, timeout-minutes, GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, jobs, contract (+29 more)

### Community 33 - "Community 33"
Cohesion: 0.09
Nodes (24): _anchor_error(), _anchor_latest(), _anchor_separate(), consume_owner_shadow_challenge(), _hex_digest(), init_owner_rollback_anchor(), init_owner_shadow_ledger(), issue_owner_shadow_challenge() (+16 more)

### Community 34 - "Community 34"
Cohesion: 0.11
Nodes (24): acknowledge(), active_report(), apply_replay(), apply_withdrawal_replay(), build_preview(), cancel_pending_task(), capture_effects(), check_approval() (+16 more)

### Community 35 - "Community 35"
Cohesion: 0.08
Nodes (3): current_edges(), reachable(), V3Tests

### Community 37 - "Community 37"
Cohesion: 0.09
Nodes (16): main(), resolve_schema(), validate_endpoints(), load_candidate(), compare_parameters(), final_parameters(), normalize_expected(), observed_parameters() (+8 more)

### Community 38 - "Community 38"
Cohesion: 0.06
Nodes (35): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, GEMINI_API_KEY (+27 more)

### Community 40 - "Community 40"
Cohesion: 0.11
Nodes (24): allowed(), describe_next(), display_label(), next_task(), outcomes(), result_code(), workflow_graph(), edge() (+16 more)

### Community 41 - "Community 41"
Cohesion: 0.15
Nodes (12): AttemptLedger, BudgetDenied, load_allocation(), unsigned(), verify_append_only(), authorized(), committed_ledger(), main() (+4 more)

### Community 42 - "Community 42"
Cohesion: 0.10
Nodes (27): PageContext, readChatPageContext(), agentRequest(), AnimalAction, managerQuestions, newId(), origins, ScheduleCard() (+19 more)

### Community 43 - "Community 43"
Cohesion: 0.12
Nodes (21): recompute_owner_review_packet(), active_state(), append_only_errors(), audit(), blob(), changes(), check_append_history(), check_reference() (+13 more)

### Community 44 - "Community 44"
Cohesion: 0.09
Nodes (3): collect(), guide(), WorkflowDialogueTests

### Community 45 - "Community 45"
Cohesion: 0.11
Nodes (20): dependencies, lucide-react@^0.468.0, react@^18.3.1, react-dom@^18.3.1, react-router-dom@^6.28.0, @tanstack/react-query@^5.59.0, aiGuidance(), guidance (+12 more)

### Community 47 - "Community 47"
Cohesion: 0.09
Nodes (3): WeeklyTests, write(), commit()

### Community 48 - "Community 48"
Cohesion: 0.11
Nodes (22): audit(), clip_model(), clip_vector(), cosine(), image_signature(), mount(), manager(), photos() (+14 more)

### Community 49 - "Community 49"
Cohesion: 0.07
Nodes (7): new_local_photo_writes(), track(), write(), mount_recovery_routes(), amendment_photo(), submit_amendment(), report()

### Community 50 - "Community 50"
Cohesion: 0.12
Nodes (23): CameraCapture(), close(), select(), startCamera(), stopTracks(), takePhoto(), cameraError(), preparePhoto() (+15 more)

### Community 51 - "Community 51"
Cohesion: 0.07
Nodes (30): runs-on, steps, run, defaults, runs-on, steps, jobs, backend (+22 more)

### Community 52 - "Community 52"
Cohesion: 0.17
Nodes (9): events(), insert(), ReportHistoryTests, fails(), replay(), signature(), setup(), submit() (+1 more)

### Community 54 - "Community 54"
Cohesion: 0.14
Nodes (21): evaluate(), apply_test(), conflict(), context_test(), date_test(), denied(), duplicate(), execute() (+13 more)

### Community 55 - "Community 55"
Cohesion: 0.10
Nodes (12): validate(), analyze(), analyze_input(), Observation, PhotoAnalysisInput, amendment_note(), empty_note(), current_projection() (+4 more)

### Community 56 - "Community 56"
Cohesion: 0.21
Nodes (19): amend(), bind_origins(), digest(), dump(), exists(), get_row(), key_of(), _last_observation() (+11 more)

### Community 57 - "Community 57"
Cohesion: 0.09
Nodes (27): devDependencies, autoprefixer@^10.4.0, postcss@^8.4.0, tailwindcss@^3.4.0, @types/react@^18.3.0, @types/react-dom@^18.3.0, typescript@^5.6.0, vite@^5.4.0 (+19 more)

### Community 58 - "Community 58"
Cohesion: 0.17
Nodes (18): report_date_rule(), report_draft(), cancel_session(), clinical_hash(), confirm(), dump(), live_status(), load() (+10 more)

### Community 59 - "Community 59"
Cohesion: 0.12
Nodes (16): App(), links, pageLabel(), staffLinks, ResourceImpactReminder(), AgentEvaluation(), examples, FlowGraph() (+8 more)

### Community 60 - "Community 60"
Cohesion: 0.08
Nodes (23): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, jobs, replay-fixed-history, name (+15 more)

### Community 61 - "Community 61"
Cohesion: 0.21
Nodes (19): assignment_conflicts(), earliest_allows(), daily_limit(), eligible(), fixed_task(), local_solve(), expansion_fields(), try_local() (+11 more)

### Community 62 - "Community 62"
Cohesion: 0.19
Nodes (14): AmendmentCard(), useChatPageContext(), NotificationCenter(), taipeiToday(), ErrorView(), displayTaskLabel(), healthGroupTitle, healthTaskLabels (+6 more)

### Community 63 - "Community 63"
Cohesion: 0.18
Nodes (10): acceptance_snapshot(), classifications(), clustered_interval(), compare(), reduction(), summarize(), timings(), validated_index() (+2 more)

### Community 65 - "Community 65"
Cohesion: 0.19
Nodes (15): build_withdrawal_plan(), child_decisions(), completed_replay(), dependencies(), independent_clinical_source(), link(), preview_fingerprint(), restore_clinical() (+7 more)

### Community 66 - "Community 66"
Cohesion: 0.17
Nodes (15): AnimalForm(), defaults, CarePhotoHistory(), Thumbnail(), AnimalCreate(), AnimalDetail(), healthLabel(), tri() (+7 more)

### Community 70 - "Community 70"
Cohesion: 0.12
Nodes (4): ask(), preview(), now(), preview()

### Community 71 - "Community 71"
Cohesion: 0.20
Nodes (11): _canonical(), _clinical_date(), collect(), _owned(), parse_canonical(), _parts(), query_requests(), _resolve() (+3 more)

### Community 72 - "Community 72"
Cohesion: 0.22
Nodes (5): from_surgery(), SemanticClassificationTests, SharedMigrationTests, ensure_shift_event_day(), migrate_schema()

### Community 74 - "Community 74"
Cohesion: 0.22
Nodes (10): audit(), metrics(), migrate(), insert(), key(), replay(), scope_column(), scope_expr() (+2 more)

### Community 75 - "Community 75"
Cohesion: 0.13
Nodes (14): compilerOptions, allowImportingTsExtensions, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+6 more)

### Community 77 - "Community 77"
Cohesion: 0.19
Nodes (7): decision_endpoint(), decorate(), call(), decision_trace(), measured(), call(), receipt_ref()

### Community 80 - "Community 80"
Cohesion: 0.29
Nodes (12): steps, steps, AGENT_BACKEND_DIR, steps, steps, env, if, name (+4 more)

### Community 81 - "Community 81"
Cohesion: 0.17
Nodes (12): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, SHELTER_AUTH_PASSWORDS, SHELTER_MODEL_MODE, SHELTER_PHOTO_BUCKET, SHELTER_REQUIRE_OBJECT_STORAGE, VITE_API_URL (+4 more)

### Community 84 - "Community 84"
Cohesion: 0.24
Nodes (5): _encode(), _hash(), migrate(), verify(), FunctionRegistryTests

### Community 85 - "Community 85"
Cohesion: 0.18
Nodes (11): repetitions, run_real_gemini, workflow_dispatch, default, description, options, type, default (+3 more)

### Community 86 - "Community 86"
Cohesion: 0.18
Nodes (11): with, cache, cache-dependency-path, fetch-depth, if-no-files-found, name, node-version, path (+3 more)

### Community 87 - "Community 87"
Cohesion: 0.18
Nodes (10): if, needs, runs-on, timeout-minutes, jobs, frontend-build, name, permissions (+2 more)

### Community 88 - "Community 88"
Cohesion: 0.18
Nodes (11): tested_sha, on, pull_request, push, workflow_dispatch, branches, branches, default (+3 more)

### Community 89 - "Community 89"
Cohesion: 0.18
Nodes (11): with, cache, cache-dependency-path, fetch-depth, if-no-files-found, name, node-version, path (+3 more)

### Community 91 - "Community 91"
Cohesion: 0.20
Nodes (9): migrate(), migrate(), migrate(), migrate(), migrate(), migrate(), migrate(), migrate() (+1 more)

### Community 92 - "Community 92"
Cohesion: 0.20
Nodes (9): name, on, pull_request, push, permissions, contents, branches, branches (+1 more)

### Community 93 - "Community 93"
Cohesion: 0.20
Nodes (10): runs-on, run, defaults, runs-on, runs-on, jobs, backend, frontend (+2 more)

### Community 94 - "Community 94"
Cohesion: 0.33
Nodes (10): steps, steps, steps, steps, continue-on-error, if, name, run (+2 more)

### Community 95 - "Community 95"
Cohesion: 0.20
Nodes (9): runs-on, runs-on, timeout-minutes, jobs, budget-contract, dry-run, name, permissions (+1 more)

### Community 96 - "Community 96"
Cohesion: 0.20
Nodes (10): with, if-no-files-found, merge-multiple, name, node-version, path, pattern, persist-credentials (+2 more)

### Community 97 - "Community 97"
Cohesion: 0.20
Nodes (10): with, if-no-files-found, merge-multiple, name, path, pattern, persist-credentials, python-version (+2 more)

### Community 98 - "Community 98"
Cohesion: 0.42
Nodes (6): day_range(), execute(), hours(), overlap(), period_bounds(), staff_metrics()

### Community 99 - "Community 99"
Cohesion: 0.25
Nodes (9): strategy, runs-on, strategy, timeout-minutes, fixed-baselines, commit, rows, fail-fast (+1 more)

### Community 101 - "Community 101"
Cohesion: 0.22
Nodes (8): buildCommand, main, git, deploymentEnabled, installCommand, outputDirectory, rewrites, $schema

### Community 102 - "Community 102"
Cohesion: 0.39
Nodes (4): advance_turn(), draft_decision(), Phase, transition()

### Community 103 - "Community 103"
Cohesion: 0.29
Nodes (3): duration_estimate(), replay(), run_workload()

### Community 104 - "Community 104"
Cohesion: 0.25
Nodes (7): jobs, pilot, name, permissions, contents, runs-on, timeout-minutes

### Community 105 - "Community 105"
Cohesion: 0.25
Nodes (8): CHATBOT_PILOT_REPORT, GEMINI_API_KEY, GOOGLE_API_KEY, LLM_DATA_APPROVED, LLM_ENABLED, LLM_MAX_REQUESTS_PER_DAY, LLM_MAX_REQUESTS_PER_MINUTE, env

### Community 106 - "Community 106"
Cohesion: 0.43
Nodes (8): steps, steps, steps, if, name, run, uses, working-directory

### Community 107 - "Community 107"
Cohesion: 0.25
Nodes (8): plan, base, gate_changed, head, runtime_changed, outputs, runs-on, timeout-minutes

### Community 111 - "Community 111"
Cohesion: 0.29
Nodes (7): cancel-in-progress, group, real-gemini, concurrency, if, runs-on, timeout-minutes

### Community 112 - "Community 112"
Cohesion: 0.29
Nodes (7): on, pull_request, push, workflow_dispatch, branches, branches, paths-ignore

### Community 113 - "Community 113"
Cohesion: 0.29
Nodes (7): mock-workflow, mode, runs-on, strategy, timeout-minutes, fail-fast, matrix

### Community 114 - "Community 114"
Cohesion: 0.29
Nodes (7): on, pull_request, push, workflow_dispatch, branches, branches, paths-ignore

### Community 115 - "Community 115"
Cohesion: 0.43
Nodes (7): steps, steps, steps, id, name, run, uses

### Community 116 - "Community 116"
Cohesion: 0.38
Nodes (3): AmendmentContract, build_test(), test()

### Community 117 - "Community 117"
Cohesion: 0.40
Nodes (3): query(), neighbor_order(), rank()

### Community 123 - "Community 123"
Cohesion: 0.70
Nodes (5): _workflow_evaluation(), guard_rate(), metric(), pct(), score()

### Community 126 - "Community 126"
Cohesion: 0.40
Nodes (5): BEFORE, GH_TOKEN, HEAD, TESTED_SHA, env

### Community 127 - "Community 127"
Cohesion: 0.40
Nodes (5): if, needs, runs-on, timeout-minutes, evidence

### Community 131 - "Community 131"
Cohesion: 0.70
Nodes (4): fault(), files(), fk_connection(), snapshot()

### Community 132 - "Community 132"
Cohesion: 0.50
Nodes (4): AGENT_BACKEND_DIR, CHATBOT_TEST_GEMINI_API_KEY, RESEARCH_REPETITIONS, env

### Community 133 - "Community 133"
Cohesion: 0.50
Nodes (4): needs, runs-on, timeout-minutes, historical-analysis

### Community 134 - "Community 134"
Cohesion: 0.50
Nodes (4): paired-analysis, needs, runs-on, timeout-minutes

### Community 139 - "Community 139"
Cohesion: 0.83
Nodes (3): fault(), files(), snapshot()

## Knowledge Gaps
- **47 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `WeeklyTests` connect `Community 47` to `Community 1`, `Community 130`, `Community 131`, `Community 8`, `Community 137`, `Community 10`, `Community 138`, `Community 139`, `Community 140`, `Community 142`, `Community 143`, `Community 144`, `Community 145`, `Community 36`, `Community 53`, `Community 61`, `Community 70`, `Community 103`, `Community 110`, `Community 122`, `Community 124`?**
  _High betweenness centrality (0.085) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `mount()` (e.g. with `PhotoAnalysisInput` and `build_preview()`) actually correct?**
  _`mount()` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.05679824561403509 - nodes in this community are weakly interconnected._
- **Why does `DraftTests` connect `Community 12` to `Community 1`, `Community 37`, `Community 39`, `Community 44`, `Community 141`, `Community 13`, `Community 15`, `Community 108`, `Community 118`, `Community 119`, `Community 90`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.0593607305936073 - nodes in this community are weakly interconnected._
- **Why does `ChatbotBrowserAcceptance` connect `Community 2` to `Community 1`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Should `Community 2` be split into smaller, more focused modules?**
  _Cohesion score 0.0867579908675799 - nodes in this community are weakly interconnected._