# Graph Report - shelter-graph-wy2tojzr  (2026-12-01)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 2698 nodes · 6382 edges · 130 communities (94 shown, 36 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 136 edges (avg confidence: 0.86)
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

## God Nodes (most connected - your core abstractions)
1. `DraftTests` - 90 edges
2. `WeeklyTests` - 63 edges
3. `mount()` - 60 edges
4. `chat()` - 56 edges
5. `ChatbotBrowserAcceptance` - 44 edges
6. `V4Tests` - 43 edges
7. `RecoveryTests` - 34 edges
8. `connect()` - 32 edges
9. `DialogueTests` - 29 edges
10. `V3Tests` - 29 edges

## Surprising Connections (you probably didn't know these)
- `_workflow_evaluation()` --calls--> `run_new()`  [INFERRED]
  backend/agent_evaluation.py → tests/run_amendment_workflows.py
- `run_case()` --indirect_call--> `fixture()`  [INFERRED]
  tests/run_natural_language_candidate.py → backend/agent_evaluation.py
- `_workflow_evaluation()` --uses--> `Scenario`  [INFERRED]
  backend/agent_evaluation.py → tests/run_hybrid_scenarios.py
- `healthz()` --references--> `get()`  [EXTRACTED]
  backend/main.py → tests/test_chat_report_drafts.py
- `main()` --uses--> `DialogueTests`  [INFERRED]
  tests/generate_runtime_contract.py → tests/test_agent_live_api.py

## Import Cycles
- None detected.

## Communities (130 total, 36 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.06
Nodes (71): put(), add_staff(), allocate(), analyze_animal_photo(), animal(), animal_deworming(), animal_stays(), animal_vaccinations() (+63 more)

### Community 1 - "Community 1"
Cohesion: 0.10
Nodes (5): WeeklyTests, available(), ask(), ask(), ask()

### Community 2 - "Community 2"
Cohesion: 0.07
Nodes (5): DiagnosticTest, ArchiveTest, MissingDueDateTests, FunctionRegistryTests, Monday

### Community 3 - "Community 3"
Cohesion: 0.08
Nodes (4): AggregateProjectionTests, V4Tests, IndependentDoseTests, ClinicalScopeTests

### Community 4 - "Community 4"
Cohesion: 0.08
Nodes (33): dependencies, lucide-react@^0.468.0, react@^18.3.1, react-dom@^18.3.1, react-router-dom@^6.28.0, @tanstack/react-query@^5.59.0, App(), links (+25 more)

### Community 5 - "Community 5"
Cohesion: 0.09
Nodes (33): read_chat(), result_title(), resolve(), blocked(), dates(), decode_context(), encode_context(), followup() (+25 more)

### Community 6 - "Community 6"
Cohesion: 0.08
Nodes (22): fingerprint_database(), graph_fixture(), main(), allocate(), build(), describe(), family(), validate() (+14 more)

### Community 7 - "Community 7"
Cohesion: 0.15
Nodes (6): turn(), ChatbotBrowserAcceptance, decide(), login(), reports(), send()

### Community 8 - "Community 8"
Cohesion: 0.04
Nodes (46): runs-on, steps, timeout-minutes, BASE, GRAPHIFY_BACKEND, GRAPHIFY_QUERY_LOG_DISABLE, HEAD_BRANCH, PR_NUMBER (+38 more)

### Community 9 - "Community 9"
Cohesion: 0.06
Nodes (46): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, SHELTER_AUTH_PASSWORDS, SHELTER_MODEL_MODE, SHELTER_PHOTO_BUCKET (+38 more)

### Community 10 - "Community 10"
Cohesion: 0.14
Nodes (44): mount(), animal_photos(), apply(), as_task(), audit_task(), check_placement(), clock(), create_task() (+36 more)

### Community 11 - "Community 11"
Cohesion: 0.04
Nodes (44): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, GEMINI_API_KEY (+36 more)

### Community 12 - "Community 12"
Cohesion: 0.05
Nodes (44): env, if, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group (+36 more)

### Community 13 - "Community 13"
Cohesion: 0.13
Nodes (31): ancestor(), cli(), config_payload(), created_seconds(), decide_deployment(), digest(), document_path(), evidence_path() (+23 more)

### Community 14 - "Community 14"
Cohesion: 0.10
Nodes (22): _encode(), _hash(), migrate(), verify(), compact_indexes(), git(), main(), module_indexes() (+14 more)

### Community 15 - "Community 15"
Cohesion: 0.10
Nodes (22): apply(), bind(), plan(), active_report(), build_preview(), capture_effects(), downstream(), fact() (+14 more)

### Community 16 - "Community 16"
Cohesion: 0.07
Nodes (34): AmendmentPhotos(), EvidencePhoto(), priorityName, ScheduleColumn, Check, Photo(), TaskPhotos(), skills (+26 more)

### Community 17 - "Community 17"
Cohesion: 0.06
Nodes (39): runs-on, steps, strategy, timeout-minutes, jobs, isolated, paired-analysis, mode (+31 more)

### Community 19 - "Community 19"
Cohesion: 0.06
Nodes (37): runs-on, steps, timeout-minutes, GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, jobs, contract (+29 more)

### Community 20 - "Community 20"
Cohesion: 0.12
Nodes (7): _workflow_evaluation(), guard_rate(), metric(), pct(), score(), Scenario, DialogueTests

### Community 21 - "Community 21"
Cohesion: 0.05
Nodes (36): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, GEMINI_API_KEY (+28 more)

### Community 22 - "Community 22"
Cohesion: 0.11
Nodes (30): cancel_pending_task(), decide(), invalidate_requests(), notify_cancel(), request_correction(), stamp(), acknowledge_amendment_notice(), amendment_notices() (+22 more)

### Community 23 - "Community 23"
Cohesion: 0.12
Nodes (21): facts(), select(), summary(), measured(), observation(), canonical(), config_id(), count_event() (+13 more)

### Community 24 - "Community 24"
Cohesion: 0.09
Nodes (13): audit(), metrics(), migrate(), insert(), key(), replay(), scope_column(), scope_expr() (+5 more)

### Community 26 - "Community 26"
Cohesion: 0.11
Nodes (9): main(), migrate(), inspect(), apply(), download(), main(), main(), collect() (+1 more)

### Community 27 - "Community 27"
Cohesion: 0.15
Nodes (12): AttemptLedger, BudgetDenied, load_allocation(), unsigned(), verify_append_only(), authorized(), committed_ledger(), main() (+4 more)

### Community 28 - "Community 28"
Cohesion: 0.07
Nodes (31): runs-on, steps, run, defaults, runs-on, steps, jobs, backend (+23 more)

### Community 30 - "Community 30"
Cohesion: 0.10
Nodes (3): collect(), guide(), WorkflowDialogueTests

### Community 31 - "Community 31"
Cohesion: 0.11
Nodes (21): injury_observation(), matching_labels(), model_choice(), SemanticClassification, validate_classification(), handled(), agent_mode(), validate_tool() (+13 more)

### Community 32 - "Community 32"
Cohesion: 0.11
Nodes (27): consistencyKey, ConsistencySync(), encodePhoto(), ErrorText(), Fold(), message(), QualityPanel(), Recommendation (+19 more)

### Community 34 - "Community 34"
Cohesion: 0.21
Nodes (19): amend(), bind_origins(), digest(), dump(), exists(), get_row(), key_of(), _last_observation() (+11 more)

### Community 35 - "Community 35"
Cohesion: 0.14
Nodes (19): active_state(), append_only_errors(), audit(), blob(), changes(), check_append_history(), check_reference(), digest() (+11 more)

### Community 36 - "Community 36"
Cohesion: 0.09
Nodes (27): devDependencies, autoprefixer@^10.4.0, postcss@^8.4.0, tailwindcss@^3.4.0, @types/react@^18.3.0, @types/react-dom@^18.3.0, typescript@^5.6.0, vite@^5.4.0 (+19 more)

### Community 37 - "Community 37"
Cohesion: 0.16
Nodes (22): apply_action(), describe_edit(), draft(), dump(), migrate(), _migrate(), mount(), action() (+14 more)

### Community 38 - "Community 38"
Cohesion: 0.11
Nodes (16): ScheduleCalendar(), gridOffset(), slotHeight(), taskEnd(), addDays(), gridTime(), lunchBreak, taipeiToday() (+8 more)

### Community 39 - "Community 39"
Cohesion: 0.12
Nodes (8): evaluate_workflows(), fixture(), evaluation(), AgentRegressionTests, SemanticClassificationTests, SharedMigrationTests, WorkflowEvaluationTests, migrate_schema()

### Community 40 - "Community 40"
Cohesion: 0.15
Nodes (20): next_text(), describe_next(), display_label(), next_task(), outcomes(), workflow_graph(), edge(), node() (+12 more)

### Community 41 - "Community 41"
Cohesion: 0.11
Nodes (15): acknowledge(), apply_replay(), apply_withdrawal_replay(), check_approval(), dump(), fact_review_preview(), field_snapshot(), operation_hash() (+7 more)

### Community 42 - "Community 42"
Cohesion: 0.14
Nodes (18): audit(), Check, Command, ManualTask, mount(), check(), command(), consistency() (+10 more)

### Community 43 - "Community 43"
Cohesion: 0.13
Nodes (19): CameraCapture(), close(), select(), startCamera(), stopTracks(), takePhoto(), cameraError(), photoFile() (+11 more)

### Community 44 - "Community 44"
Cohesion: 0.23
Nodes (6): events(), insert(), ReportHistoryTests, setup(), submit(), withdraw()

### Community 45 - "Community 45"
Cohesion: 0.18
Nodes (19): evaluate(), apply_test(), conflict(), context_test(), date_test(), denied(), duplicate(), execute() (+11 more)

### Community 46 - "Community 46"
Cohesion: 0.13
Nodes (9): backend(), save(), analyze(), analyze_input(), Observation, PhotoAnalysisInput, amendment_note(), empty_note() (+1 more)

### Community 48 - "Community 48"
Cohesion: 0.14
Nodes (21): PageContext, readChatPageContext(), agentRequest(), AnimalAction, managerQuestions, newId(), origins, ShelterChat() (+13 more)

### Community 49 - "Community 49"
Cohesion: 0.08
Nodes (23): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, jobs, replay-fixed-history, name (+15 more)

### Community 50 - "Community 50"
Cohesion: 0.18
Nodes (10): acceptance_snapshot(), classifications(), clustered_interval(), compare(), reduction(), summarize(), timings(), validated_index() (+2 more)

### Community 51 - "Community 51"
Cohesion: 0.20
Nodes (16): build_withdrawal_plan(), child_decisions(), child_id(), completed_replay(), dependencies(), from_surgery(), independent_clinical_source(), link() (+8 more)

### Community 52 - "Community 52"
Cohesion: 0.16
Nodes (12): main(), resolve_schema(), validate_endpoints(), drafts(), main(), observed_function(), run_case(), setup_case() (+4 more)

### Community 53 - "Community 53"
Cohesion: 0.14
Nodes (7): evaluate(), git(), inventory(), main(), compare(), compare(), compare()

### Community 54 - "Community 54"
Cohesion: 0.15
Nodes (11): _availability(), _current(), _exists(), expand(), _instance(), _manual_or_report(), _order(), register() (+3 more)

### Community 56 - "Community 56"
Cohesion: 0.20
Nodes (17): clip_model(), clip_vector(), cosine(), image_signature(), mount(), manager(), photos(), compare() (+9 more)

### Community 57 - "Community 57"
Cohesion: 0.15
Nodes (14): choices(), allowed(), result_code(), _canonical(), _clinical_date(), collect(), _owned(), parse_canonical() (+6 more)

### Community 58 - "Community 58"
Cohesion: 0.22
Nodes (15): report_draft(), cancel_session(), clinical_hash(), confirm(), dump(), live_status(), load(), migrate() (+7 more)

### Community 59 - "Community 59"
Cohesion: 0.18
Nodes (15): AnimalForm(), defaults, CarePhotoHistory(), Thumbnail(), useChatPageContext(), PhotoComparison(), AnimalDetail(), healthLabel() (+7 more)

### Community 63 - "Community 63"
Cohesion: 0.19
Nodes (6): page_task(), PageContext, answer(), dispatch(), current_edges(), reachable()

### Community 65 - "Community 65"
Cohesion: 0.19
Nodes (10): adjacentQuarterHourPairs(), DailyTimeline(), fmt(), minutes(), priorityColor(), Props, TimelineTask, TimeColumn (+2 more)

### Community 66 - "Community 66"
Cohesion: 0.13
Nodes (14): compilerOptions, allowImportingTsExtensions, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+6 more)

### Community 67 - "Community 67"
Cohesion: 0.27
Nodes (8): AmendmentCard(), displayTaskLabel(), healthGroupTitle, healthTaskLabels, reportText(), taskTypePriority(), orderedHealthLabels, AmendmentReviews()

### Community 72 - "Community 72"
Cohesion: 0.17
Nodes (11): name, on, pull_request, push, workflow_dispatch, permissions, contents, branches (+3 more)

### Community 73 - "Community 73"
Cohesion: 0.29
Nodes (12): steps, steps, AGENT_BACKEND_DIR, steps, steps, env, if, name (+4 more)

### Community 74 - "Community 74"
Cohesion: 0.17
Nodes (11): jobs, paired-analysis, pilot, name, needs, runs-on, timeout-minutes, permissions (+3 more)

### Community 76 - "Community 76"
Cohesion: 0.18
Nodes (10): migrate(), migrate(), migrate(), migrate(), migrate(), migrate(), migrate(), migrate() (+2 more)

### Community 77 - "Community 77"
Cohesion: 0.18
Nodes (10): name, on, pull_request, push, permissions, contents, branches, paths-ignore (+2 more)

### Community 78 - "Community 78"
Cohesion: 0.18
Nodes (11): repetitions, run_real_gemini, workflow_dispatch, default, description, options, type, default (+3 more)

### Community 79 - "Community 79"
Cohesion: 0.18
Nodes (11): with, cache, cache-dependency-path, fetch-depth, if-no-files-found, name, node-version, path (+3 more)

### Community 80 - "Community 80"
Cohesion: 0.18
Nodes (10): if, needs, runs-on, timeout-minutes, jobs, frontend-build, name, permissions (+2 more)

### Community 81 - "Community 81"
Cohesion: 0.18
Nodes (11): tested_sha, on, pull_request, push, workflow_dispatch, branches, branches, default (+3 more)

### Community 82 - "Community 82"
Cohesion: 0.18
Nodes (11): with, cache, cache-dependency-path, fetch-depth, if-no-files-found, name, node-version, path (+3 more)

### Community 83 - "Community 83"
Cohesion: 0.25
Nodes (5): capture(), seed_workbench(), capture(), compare(), replay_font_assets()

### Community 85 - "Community 85"
Cohesion: 0.29
Nodes (3): inspect(), diagnose(), source_evidence()

### Community 86 - "Community 86"
Cohesion: 0.24
Nodes (5): _active(), record_dependency(), record_submission(), record_withdrawal(), bind()

### Community 87 - "Community 87"
Cohesion: 0.20
Nodes (10): runs-on, run, defaults, runs-on, runs-on, jobs, backend, frontend (+2 more)

### Community 88 - "Community 88"
Cohesion: 0.33
Nodes (10): steps, steps, steps, steps, continue-on-error, if, name, run (+2 more)

### Community 89 - "Community 89"
Cohesion: 0.20
Nodes (10): with, if-no-files-found, merge-multiple, name, node-version, path, pattern, persist-credentials (+2 more)

### Community 90 - "Community 90"
Cohesion: 0.20
Nodes (10): with, if-no-files-found, merge-multiple, name, path, pattern, persist-credentials, python-version (+2 more)

### Community 91 - "Community 91"
Cohesion: 0.42
Nodes (6): day_range(), execute(), hours(), overlap(), period_bounds(), staff_metrics()

### Community 92 - "Community 92"
Cohesion: 0.36
Nodes (7): AnimalList(), setHealth(), setQ(), setSpecies(), setStay(), setTask(), update()

### Community 93 - "Community 93"
Cohesion: 0.22
Nodes (9): runs-on, runs-on, timeout-minutes, jobs, budget-contract, fixed-baselines, visual, runs-on (+1 more)

### Community 94 - "Community 94"
Cohesion: 0.25
Nodes (9): runs-on, strategy, timeout-minutes, strategy, dry-run, commit, rows, fail-fast (+1 more)

### Community 95 - "Community 95"
Cohesion: 0.22
Nodes (9): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, SHELTER_AUTH_PASSWORDS, SHELTER_MODEL_MODE, SHELTER_PHOTO_BUCKET, SHELTER_REQUIRE_OBJECT_STORAGE, VITE_API_URL (+1 more)

### Community 97 - "Community 97"
Cohesion: 0.22
Nodes (8): buildCommand, main, git, deploymentEnabled, installCommand, outputDirectory, rewrites, $schema

### Community 98 - "Community 98"
Cohesion: 0.39
Nodes (4): advance_turn(), draft_decision(), Phase, transition()

### Community 99 - "Community 99"
Cohesion: 0.25
Nodes (8): CHATBOT_PILOT_REPORT, GEMINI_API_KEY, GOOGLE_API_KEY, LLM_DATA_APPROVED, LLM_ENABLED, LLM_MAX_REQUESTS_PER_DAY, LLM_MAX_REQUESTS_PER_MINUTE, env

### Community 100 - "Community 100"
Cohesion: 0.43
Nodes (8): steps, steps, steps, if, name, run, uses, working-directory

### Community 101 - "Community 101"
Cohesion: 0.25
Nodes (8): on, pull_request, push, workflow_dispatch, branches, paths-ignore, branches, paths-ignore

### Community 102 - "Community 102"
Cohesion: 0.25
Nodes (8): plan, base, gate_changed, head, runtime_changed, outputs, runs-on, timeout-minutes

### Community 104 - "Community 104"
Cohesion: 0.29
Nodes (7): cancel-in-progress, group, real-gemini, concurrency, if, runs-on, timeout-minutes

### Community 105 - "Community 105"
Cohesion: 0.29
Nodes (7): mock-workflow, mode, runs-on, strategy, timeout-minutes, fail-fast, matrix

### Community 106 - "Community 106"
Cohesion: 0.43
Nodes (7): steps, steps, steps, id, name, run, uses

### Community 107 - "Community 107"
Cohesion: 0.38
Nodes (3): AmendmentContract, build_test(), test()

### Community 111 - "Community 111"
Cohesion: 0.40
Nodes (5): BEFORE, GH_TOKEN, HEAD, TESTED_SHA, env

### Community 112 - "Community 112"
Cohesion: 0.40
Nodes (5): if, needs, runs-on, timeout-minutes, evidence

### Community 115 - "Community 115"
Cohesion: 0.50
Nodes (4): AGENT_BACKEND_DIR, CHATBOT_TEST_GEMINI_API_KEY, RESEARCH_REPETITIONS, env

### Community 116 - "Community 116"
Cohesion: 0.50
Nodes (4): needs, runs-on, timeout-minutes, historical-analysis

## Knowledge Gaps
- **36 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DraftTests` connect `Community 18` to `Community 2`, `Community 69`, `Community 5`, `Community 103`, `Community 118`, `Community 119`, `Community 122`, `Community 29`, `Community 126`, `Community 127`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `mount()` (e.g. with `PhotoAnalysisInput` and `check_placement()`) actually correct?**
  _`mount()` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.06255012028869286 - nodes in this community are weakly interconnected._
- **Why does `mount()` connect `Community 10` to `Community 0`, `Community 37`, `Community 5`, `Community 39`, `Community 42`, `Community 46`, `Community 47`, `Community 51`, `Community 23`, `Community 56`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.096579476861167 - nodes in this community are weakly interconnected._
- **Why does `ChatbotBrowserAcceptance` connect `Community 7` to `Community 2`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Should `Community 2` be split into smaller, more focused modules?**
  _Cohesion score 0.06829488919041157 - nodes in this community are weakly interconnected._