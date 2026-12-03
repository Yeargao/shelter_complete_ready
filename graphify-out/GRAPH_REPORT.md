# Graph Report - shelter-graph-5bdn8hqt  (2026-12-03)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 3110 nodes · 7393 edges · 158 communities (108 shown, 50 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 192 edges (avg confidence: 0.85)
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
- Community 10
- Community 11
- Community 12
- Community 13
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
- Community 33
- Community 34
- Community 35
- Community 36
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
- Community 126
- Community 127
- Community 128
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
- Community 145
- Community 146
- Community 147

## God Nodes (most connected - your core abstractions)
1. `WeeklyTests` - 126 edges
2. `DraftTests` - 121 edges
3. `mount()` - 83 edges
4. `chat()` - 70 edges
5. `ChatbotBrowserAcceptance` - 45 edges
6. `V4Tests` - 43 edges
7. `send()` - 43 edges
8. `RecoveryTests` - 34 edges
9. `connect()` - 33 edges
10. `V3Tests` - 32 edges

## Surprising Connections (you probably didn't know these)
- `submit()` --indirect_call--> `move()`  [INFERRED]
  tests/test_weekly_schedule.py → backend/weekly_schedule.py
- `observed_parameters()` --calls--> `decode_context()`  [INFERRED]
  tests/nl_development_metrics.py → backend/chat_intent.py
- `_workflow_evaluation()` --calls--> `run_new()`  [INFERRED]
  backend/agent_evaluation.py → tests/run_amendment_workflows.py
- `run_case()` --indirect_call--> `fixture()`  [INFERRED]
  tests/run_natural_language_candidate.py → backend/agent_evaluation.py
- `compare()` --indirect_call--> `signature()`  [INFERRED]
  backend/ai_tools.py → tests/test_report_history.py

## Import Cycles
- None detected.

## Communities (158 total, 50 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.06
Nodes (7): operation_hash(), prior_operation(), review_fact(), save_operation(), ArchiveTest, FunctionRegistryTests, DemoRosterTest

### Community 1 - "Community 1"
Cohesion: 0.05
Nodes (44): priorityName, ScheduleCalendar(), gridOffset(), slotHeight(), taskEnd(), ScheduleColumn, addDays(), gridTime() (+36 more)

### Community 2 - "Community 2"
Cohesion: 0.08
Nodes (4): AggregateProjectionTests, V4Tests, IndependentDoseTests, ClinicalScopeTests

### Community 3 - "Community 3"
Cohesion: 0.08
Nodes (30): knowledge_receipt(), knowledge_source_file_hashes(), _encode(), _hash(), migrate(), verify(), audit(), compact_indexes() (+22 more)

### Community 4 - "Community 4"
Cohesion: 0.08
Nodes (41): evaluate_workflows(), ActionInput, admin_action_preview_state(), admin_action_projection(), admin_action_session(), AdminActionInput, AdminPreviewInput, AgentInput (+33 more)

### Community 5 - "Community 5"
Cohesion: 0.06
Nodes (48): PageContext, readChatPageContext(), agentRequest(), AnimalAction, managerQuestions, newId(), origins, ShelterChat() (+40 more)

### Community 6 - "Community 6"
Cohesion: 0.12
Nodes (51): mount(), apply(), as_task(), audit_task(), authorized_chat_origin(), build_preview(), cancel_chat_preview(), check_event_baseline() (+43 more)

### Community 7 - "Community 7"
Cohesion: 0.09
Nodes (29): App(), links, pageLabel(), staffLinks, aiGuidance(), guidance, LlmUsage(), statusLabels (+21 more)

### Community 8 - "Community 8"
Cohesion: 0.06
Nodes (4): DraftTests, submit(), prepare(), send()

### Community 10 - "Community 10"
Cohesion: 0.15
Nodes (6): turn(), ChatbotBrowserAcceptance, decide(), login(), reports(), send()

### Community 12 - "Community 12"
Cohesion: 0.09
Nodes (31): read_chat(), result_title(), resolve(), blocked(), encode_context(), followup(), has(), injection() (+23 more)

### Community 13 - "Community 13"
Cohesion: 0.04
Nodes (46): runs-on, steps, timeout-minutes, BASE, GRAPHIFY_BACKEND, GRAPHIFY_QUERY_LOG_DISABLE, HEAD_BRANCH, PR_NUMBER (+38 more)

### Community 14 - "Community 14"
Cohesion: 0.05
Nodes (46): env, if, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group (+38 more)

### Community 15 - "Community 15"
Cohesion: 0.06
Nodes (46): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, SHELTER_AUTH_PASSWORDS, SHELTER_MODEL_MODE, SHELTER_PHOTO_BUCKET (+38 more)

### Community 16 - "Community 16"
Cohesion: 0.04
Nodes (44): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, GEMINI_API_KEY (+36 more)

### Community 17 - "Community 17"
Cohesion: 0.13
Nodes (31): ancestor(), cli(), config_payload(), created_seconds(), decide_deployment(), digest(), document_path(), evidence_path() (+23 more)

### Community 18 - "Community 18"
Cohesion: 0.07
Nodes (5): answer(), dispatch(), current_edges(), reachable(), V3Tests

### Community 19 - "Community 19"
Cohesion: 0.11
Nodes (32): decode_context(), audit(), candidates(), Check, Command, Handover, ManualTask, migrate() (+24 more)

### Community 20 - "Community 20"
Cohesion: 0.09
Nodes (28): asserted_execution(), choices(), injury_observation(), matching_labels(), model_choice(), SemanticClassification, validate_classification(), handled() (+20 more)

### Community 21 - "Community 21"
Cohesion: 0.11
Nodes (15): AttemptLedger, BudgetDenied, load_allocation(), unsigned(), verify_append_only(), main(), authorized(), committed_ledger() (+7 more)

### Community 22 - "Community 22"
Cohesion: 0.10
Nodes (34): apply(), validate(), acknowledge(), active_report(), cancel_pending_task(), check_approval(), decide(), invalidate_requests() (+26 more)

### Community 23 - "Community 23"
Cohesion: 0.10
Nodes (27): AmendmentCard(), AmendmentPhotos(), EvidencePhoto(), CameraCapture(), close(), select(), startCamera(), stopTracks() (+19 more)

### Community 24 - "Community 24"
Cohesion: 0.06
Nodes (39): runs-on, steps, strategy, timeout-minutes, jobs, isolated, paired-analysis, mode (+31 more)

### Community 25 - "Community 25"
Cohesion: 0.12
Nodes (7): _workflow_evaluation(), guard_rate(), metric(), pct(), score(), Scenario, DialogueTests

### Community 26 - "Community 26"
Cohesion: 0.10
Nodes (25): next_text(), allowed(), describe_next(), display_label(), next_task(), outcomes(), result_code(), workflow_graph() (+17 more)

### Community 27 - "Community 27"
Cohesion: 0.07
Nodes (35): dependencies, lucide-react@^0.468.0, react@^18.3.1, react-dom@^18.3.1, react-router-dom@^6.28.0, @tanstack/react-query@^5.59.0, devDependencies, autoprefixer@^10.4.0 (+27 more)

### Community 28 - "Community 28"
Cohesion: 0.06
Nodes (37): runs-on, steps, timeout-minutes, GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, jobs, contract (+29 more)

### Community 29 - "Community 29"
Cohesion: 0.09
Nodes (3): ask(), preview(), ask()

### Community 30 - "Community 30"
Cohesion: 0.05
Nodes (36): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, GEMINI_API_KEY (+28 more)

### Community 31 - "Community 31"
Cohesion: 0.12
Nodes (16): fingerprint_database(), graph_fixture(), main(), allocate(), build(), describe(), family(), validate() (+8 more)

### Community 33 - "Community 33"
Cohesion: 0.11
Nodes (24): bind(), plan(), apply_replay(), apply_withdrawal_replay(), build_preview(), capture_effects(), downstream(), dump() (+16 more)

### Community 34 - "Community 34"
Cohesion: 0.09
Nodes (3): collect(), guide(), WorkflowDialogueTests

### Community 35 - "Community 35"
Cohesion: 0.12
Nodes (26): AnimalForm(), defaults, CarePhotoHistory(), Thumbnail(), useChatPageContext(), ErrorText(), Fold(), message() (+18 more)

### Community 36 - "Community 36"
Cohesion: 0.07
Nodes (31): runs-on, steps, run, defaults, runs-on, steps, jobs, backend (+23 more)

### Community 39 - "Community 39"
Cohesion: 0.10
Nodes (4): fixture(), SemanticClassificationTests, MissingDueDateTests, Monday

### Community 40 - "Community 40"
Cohesion: 0.11
Nodes (14): load_candidate(), compare_parameters(), final_parameters(), normalize_expected(), observed_parameters(), summarize_diagnostics(), summarize(), drafts() (+6 more)

### Community 41 - "Community 41"
Cohesion: 0.17
Nodes (9): events(), insert(), ReportHistoryTests, fails(), replay(), signature(), setup(), submit() (+1 more)

### Community 42 - "Community 42"
Cohesion: 0.11
Nodes (21): audit(), clip_model(), clip_vector(), cosine(), image_signature(), mount(), manager(), photos() (+13 more)

### Community 43 - "Community 43"
Cohesion: 0.10
Nodes (9): main(), inspect(), apply(), download(), main(), main(), main(), resolve_schema() (+1 more)

### Community 44 - "Community 44"
Cohesion: 0.10
Nodes (10): migrate(), diagnose(), source_evidence(), capture(), seed_workbench(), collect(), seed(), capture() (+2 more)

### Community 45 - "Community 45"
Cohesion: 0.14
Nodes (19): active_state(), append_only_errors(), audit(), blob(), changes(), check_append_history(), check_reference(), digest() (+11 more)

### Community 46 - "Community 46"
Cohesion: 0.18
Nodes (19): facts(), select(), summary(), observation(), canonical(), config_id(), count_event(), day_key() (+11 more)

### Community 47 - "Community 47"
Cohesion: 0.24
Nodes (19): amend(), bind_origins(), digest(), dump(), exists(), get_row(), key_of(), _last_observation() (+11 more)

### Community 48 - "Community 48"
Cohesion: 0.18
Nodes (18): build_withdrawal_plan(), child_decisions(), child_id(), completed_replay(), dependencies(), from_surgery(), independent_clinical_source(), link() (+10 more)

### Community 49 - "Community 49"
Cohesion: 0.18
Nodes (17): report_date_rule(), report_draft(), cancel_session(), clinical_hash(), confirm(), dump(), live_status(), load() (+9 more)

### Community 51 - "Community 51"
Cohesion: 0.08
Nodes (23): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, jobs, replay-fixed-history, name (+15 more)

### Community 52 - "Community 52"
Cohesion: 0.13
Nodes (8): evaluate(), git(), inventory(), main(), compare(), incomplete_inventory(), compare(), compare()

### Community 53 - "Community 53"
Cohesion: 0.19
Nodes (18): evaluate(), apply_test(), conflict(), context_test(), date_test(), denied(), duplicate(), execute() (+10 more)

### Community 54 - "Community 54"
Cohesion: 0.18
Nodes (10): acceptance_snapshot(), classifications(), clustered_interval(), compare(), reduction(), summarize(), timings(), validated_index() (+2 more)

### Community 55 - "Community 55"
Cohesion: 0.15
Nodes (13): analyze_animal_photo(), auth_guard(), change_task(), login(), LoginInput, month_after(), queue_followup(), refresh_consistency_safely() (+5 more)

### Community 57 - "Community 57"
Cohesion: 0.13
Nodes (12): read(), analyze(), analyze_input(), assignment_conflicts(), current_projection(), scoped_walk(), animal_photos(), compare_animal_photos() (+4 more)

### Community 58 - "Community 58"
Cohesion: 0.18
Nodes (18): animal(), animal_deworming(), animal_stays(), animal_vaccinations(), animals(), build_tasks(), connect(), delete_profile() (+10 more)

### Community 60 - "Community 60"
Cohesion: 0.21
Nodes (13): _availability(), _current(), _exists(), expand(), _instance(), _manual_or_report(), _order(), register() (+5 more)

### Community 62 - "Community 62"
Cohesion: 0.18
Nodes (14): AnimalExitInput, AnimalReadmitInput, check_stay_preview(), exit_animal(), exit_in_transaction(), exit_preview(), optimize_week_alias(), preview_stay_transition() (+6 more)

### Community 64 - "Community 64"
Cohesion: 0.12
Nodes (4): ask(), preview(), now(), preview()

### Community 65 - "Community 65"
Cohesion: 0.20
Nodes (11): _canonical(), _clinical_date(), collect(), _owned(), parse_canonical(), _parts(), query_requests(), _resolve() (+3 more)

### Community 66 - "Community 66"
Cohesion: 0.19
Nodes (5): migrate(), migrate(), SharedMigrationTests, ensure_shift_event_day(), migrate_schema()

### Community 68 - "Community 68"
Cohesion: 0.18
Nodes (7): backend(), new_local_photo_writes(), track(), write(), save(), submit_amendment(), commit()

### Community 69 - "Community 69"
Cohesion: 0.18
Nodes (4): Observation, PhotoAnalysisInput, amendment_note(), empty_note()

### Community 70 - "Community 70"
Cohesion: 0.19
Nodes (10): adjacentQuarterHourPairs(), DailyTimeline(), fmt(), minutes(), priorityColor(), Props, TimelineTask, TimeColumn (+2 more)

### Community 71 - "Community 71"
Cohesion: 0.13
Nodes (14): compilerOptions, allowImportingTsExtensions, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+6 more)

### Community 74 - "Community 74"
Cohesion: 0.19
Nodes (7): decision_endpoint(), decorate(), call(), decision_trace(), measured(), call(), receipt_ref()

### Community 75 - "Community 75"
Cohesion: 0.30
Nodes (14): allocate(), effective_capacity(), find_slot(), quarter(), quarter_time(), _reassign_in_tx(), scheduling_priority_weight(), shift_break_windows() (+6 more)

### Community 78 - "Community 78"
Cohesion: 0.19
Nodes (6): _active_sources(), evaluate(), set_groups(), _sources(), matches(), matches_instance()

### Community 80 - "Community 80"
Cohesion: 0.21
Nodes (10): AnimalInput, batch_reassign(), BatchRequest, create_animal(), create_profile(), ProfileInput, reassign_task(), ReassignRequest (+2 more)

### Community 81 - "Community 81"
Cohesion: 0.21
Nodes (5): classify(), diagnose(), inventory(), timestamp(), outcome()

### Community 82 - "Community 82"
Cohesion: 0.29
Nodes (9): earliest_allows(), local_expansion_skip_reason(), fixed_task(), local_solve(), expansion_fields(), try_local(), placement(), solve() (+1 more)

### Community 83 - "Community 83"
Cohesion: 0.17
Nodes (11): name, on, pull_request, push, workflow_dispatch, permissions, contents, branches (+3 more)

### Community 84 - "Community 84"
Cohesion: 0.29
Nodes (12): steps, steps, AGENT_BACKEND_DIR, steps, steps, env, if, name (+4 more)

### Community 85 - "Community 85"
Cohesion: 0.17
Nodes (11): jobs, paired-analysis, pilot, name, needs, runs-on, timeout-minutes, permissions (+3 more)

### Community 87 - "Community 87"
Cohesion: 0.18
Nodes (10): migrate(), migrate(), migrate(), migrate(), migrate(), migrate(), migrate(), migrate() (+2 more)

### Community 88 - "Community 88"
Cohesion: 0.24
Nodes (9): metrics(), migrate(), insert(), key(), replay(), scope_column(), scope_expr(), verify() (+1 more)

### Community 89 - "Community 89"
Cohesion: 0.18
Nodes (10): name, on, pull_request, push, permissions, contents, branches, paths-ignore (+2 more)

### Community 90 - "Community 90"
Cohesion: 0.18
Nodes (11): repetitions, run_real_gemini, workflow_dispatch, default, description, options, type, default (+3 more)

### Community 91 - "Community 91"
Cohesion: 0.18
Nodes (11): with, cache, cache-dependency-path, fetch-depth, if-no-files-found, name, node-version, path (+3 more)

### Community 92 - "Community 92"
Cohesion: 0.18
Nodes (10): if, needs, runs-on, timeout-minutes, jobs, frontend-build, name, permissions (+2 more)

### Community 93 - "Community 93"
Cohesion: 0.18
Nodes (11): tested_sha, on, pull_request, push, workflow_dispatch, branches, branches, default (+3 more)

### Community 94 - "Community 94"
Cohesion: 0.18
Nodes (11): with, cache, cache-dependency-path, fetch-depth, if-no-files-found, name, node-version, path (+3 more)

### Community 96 - "Community 96"
Cohesion: 0.20
Nodes (10): runs-on, run, defaults, runs-on, runs-on, jobs, backend, frontend (+2 more)

### Community 97 - "Community 97"
Cohesion: 0.33
Nodes (10): steps, steps, steps, steps, continue-on-error, if, name, run (+2 more)

### Community 98 - "Community 98"
Cohesion: 0.20
Nodes (10): with, if-no-files-found, merge-multiple, name, node-version, path, pattern, persist-credentials (+2 more)

### Community 99 - "Community 99"
Cohesion: 0.20
Nodes (10): with, if-no-files-found, merge-multiple, name, path, pattern, persist-credentials, python-version (+2 more)

### Community 100 - "Community 100"
Cohesion: 0.20
Nodes (3): V3HTTPTests, V4HTTPTests, VoidHTTPTests

### Community 101 - "Community 101"
Cohesion: 0.42
Nodes (6): day_range(), execute(), hours(), overlap(), period_bounds(), staff_metrics()

### Community 102 - "Community 102"
Cohesion: 0.36
Nodes (7): AnimalList(), setHealth(), setQ(), setSpecies(), setStay(), setTask(), update()

### Community 103 - "Community 103"
Cohesion: 0.22
Nodes (9): runs-on, runs-on, timeout-minutes, jobs, budget-contract, fixed-baselines, visual, runs-on (+1 more)

### Community 104 - "Community 104"
Cohesion: 0.25
Nodes (9): runs-on, strategy, timeout-minutes, strategy, dry-run, commit, rows, fail-fast (+1 more)

### Community 105 - "Community 105"
Cohesion: 0.22
Nodes (9): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, SHELTER_AUTH_PASSWORDS, SHELTER_MODEL_MODE, SHELTER_PHOTO_BUCKET, SHELTER_REQUIRE_OBJECT_STORAGE, VITE_API_URL (+1 more)

### Community 107 - "Community 107"
Cohesion: 0.22
Nodes (8): buildCommand, main, git, deploymentEnabled, installCommand, outputDirectory, rewrites, $schema

### Community 108 - "Community 108"
Cohesion: 0.39
Nodes (4): advance_turn(), draft_decision(), Phase, transition()

### Community 109 - "Community 109"
Cohesion: 0.29
Nodes (6): reconcile_completed_followups(), resource_totals(), ResourceRequest, resources(), _resources_locked(), schedule_fixed()

### Community 110 - "Community 110"
Cohesion: 0.29
Nodes (3): duration_estimate(), replay(), run_workload()

### Community 111 - "Community 111"
Cohesion: 0.25
Nodes (8): CHATBOT_PILOT_REPORT, GEMINI_API_KEY, GOOGLE_API_KEY, LLM_DATA_APPROVED, LLM_ENABLED, LLM_MAX_REQUESTS_PER_DAY, LLM_MAX_REQUESTS_PER_MINUTE, env

### Community 112 - "Community 112"
Cohesion: 0.43
Nodes (8): steps, steps, steps, if, name, run, uses, working-directory

### Community 113 - "Community 113"
Cohesion: 0.25
Nodes (8): on, pull_request, push, workflow_dispatch, branches, paths-ignore, branches, paths-ignore

### Community 114 - "Community 114"
Cohesion: 0.25
Nodes (8): plan, base, gate_changed, head, runtime_changed, outputs, runs-on, timeout-minutes

### Community 117 - "Community 117"
Cohesion: 0.29
Nodes (5): _active(), record_submission(), record_withdrawal(), bind(), bind_report()

### Community 118 - "Community 118"
Cohesion: 0.29
Nodes (7): cancel-in-progress, group, real-gemini, concurrency, if, runs-on, timeout-minutes

### Community 119 - "Community 119"
Cohesion: 0.29
Nodes (7): mock-workflow, mode, runs-on, strategy, timeout-minutes, fail-fast, matrix

### Community 120 - "Community 120"
Cohesion: 0.43
Nodes (7): steps, steps, steps, id, name, run, uses

### Community 121 - "Community 121"
Cohesion: 0.38
Nodes (3): AmendmentContract, build_test(), test()

### Community 130 - "Community 130"
Cohesion: 0.40
Nodes (5): BEFORE, GH_TOKEN, HEAD, TESTED_SHA, env

### Community 131 - "Community 131"
Cohesion: 0.40
Nodes (5): if, needs, runs-on, timeout-minutes, evidence

### Community 136 - "Community 136"
Cohesion: 0.70
Nodes (4): fault(), files(), fk_connection(), snapshot()

### Community 137 - "Community 137"
Cohesion: 0.50
Nodes (3): add_staff(), edit_staff(), StaffInput

### Community 138 - "Community 138"
Cohesion: 0.50
Nodes (4): AGENT_BACKEND_DIR, CHATBOT_TEST_GEMINI_API_KEY, RESEARCH_REPETITIONS, env

### Community 139 - "Community 139"
Cohesion: 0.50
Nodes (4): needs, runs-on, timeout-minutes, historical-analysis

### Community 145 - "Community 145"
Cohesion: 0.83
Nodes (3): fault(), files(), snapshot()

## Knowledge Gaps
- **50 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `WeeklyTests` connect `Community 38` to `Community 128`, `Community 135`, `Community 136`, `Community 11`, `Community 142`, `Community 143`, `Community 144`, `Community 145`, `Community 148`, `Community 149`, `Community 150`, `Community 151`, `Community 26`, `Community 29`, `Community 39`, `Community 57`, `Community 64`, `Community 68`, `Community 73`, `Community 81`, `Community 110`, `Community 116`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `mount()` (e.g. with `PhotoAnalysisInput` and `build_preview()`) actually correct?**
  _`mount()` has 14 INFERRED edges - model-reasoned connections that need verification._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.0625694187338023 - nodes in this community are weakly interconnected._
- **Why does `DraftTests` connect `Community 8` to `Community 32`, `Community 34`, `Community 39`, `Community 40`, `Community 9`, `Community 12`, `Community 147`, `Community 115`, `Community 124`, `Community 125`, `Community 95`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `chat()` (e.g. with `send()` and `resource_totals()`) actually correct?**
  _`chat()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.05480225988700565 - nodes in this community are weakly interconnected._
- **Why does `mount()` connect `Community 6` to `Community 66`, `Community 68`, `Community 4`, `Community 69`, `Community 74`, `Community 42`, `Community 12`, `Community 46`, `Community 48`, `Community 50`, `Community 19`, `Community 82`, `Community 22`, `Community 55`, `Community 57`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._