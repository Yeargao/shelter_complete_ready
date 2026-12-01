# Graph Report - shelter-graph-5lz3pcue  (2026-12-01)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 2825 nodes · 6766 edges · 124 communities (89 shown, 35 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 146 edges (avg confidence: 0.86)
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
- Community 29
- Community 30
- Community 31
- Community 32
- Community 33
- Community 34
- Community 35
- Community 36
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
- Community 105
- Community 106
- Community 107
- Community 108
- Community 109
- Community 110
- Community 111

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
- `analyze_animal_photo()` --uses--> `PhotoAnalysisInput`  [INFERRED]
  backend/main.py → backend/photo_analysis.py

## Import Cycles
- None detected.

## Communities (124 total, 35 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.06
Nodes (71): put(), add_staff(), allocate(), analyze_animal_photo(), animal(), animal_deworming(), animal_stays(), animal_vaccinations() (+63 more)

### Community 1 - "Community 1"
Cohesion: 0.06
Nodes (54): backend(), read(), save(), analyze(), analyze_input(), Observation, PhotoAnalysisInput, mount_recovery_routes() (+46 more)

### Community 2 - "Community 2"
Cohesion: 0.06
Nodes (40): dashboard_forecast(), scenario_margins(), _test_residuals(), _age_group(), animal_probabilities(), _conditional_survival(), count_models(), daily_training() (+32 more)

### Community 3 - "Community 3"
Cohesion: 0.06
Nodes (12): metrics(), migrate(), insert(), key(), replay(), scope_column(), scope_expr(), verify() (+4 more)

### Community 4 - "Community 4"
Cohesion: 0.10
Nodes (5): WeeklyTests, available(), ask(), ask(), ask()

### Community 5 - "Community 5"
Cohesion: 0.07
Nodes (39): audit(), clip_model(), clip_vector(), cosine(), image_signature(), mount(), manager(), photos() (+31 more)

### Community 6 - "Community 6"
Cohesion: 0.06
Nodes (18): fixture(), main(), estimate(), main(), migrate(), SemanticClassificationTests, inspect(), apply() (+10 more)

### Community 7 - "Community 7"
Cohesion: 0.08
Nodes (34): dependencies, lucide-react@^0.468.0, react@^18.3.1, react-dom@^18.3.1, react-router-dom@^6.28.0, @tanstack/react-query@^5.59.0, App(), links (+26 more)

### Community 8 - "Community 8"
Cohesion: 0.08
Nodes (4): AggregateProjectionTests, V4Tests, IndependentDoseTests, ClinicalScopeTests

### Community 9 - "Community 9"
Cohesion: 0.08
Nodes (26): prior_operation(), _encode(), _hash(), migrate(), verify(), audit(), compact_indexes(), git() (+18 more)

### Community 10 - "Community 10"
Cohesion: 0.08
Nodes (32): AmendmentCard(), priorityName, ScheduleCalendar(), gridOffset(), slotHeight(), taskEnd(), ScheduleColumn, addDays() (+24 more)

### Community 11 - "Community 11"
Cohesion: 0.15
Nodes (6): turn(), ChatbotBrowserAcceptance, decide(), login(), reports(), send()

### Community 12 - "Community 12"
Cohesion: 0.09
Nodes (11): _workflow_evaluation(), guard_rate(), metric(), pct(), score(), fingerprint_database(), graph_fixture(), main() (+3 more)

### Community 13 - "Community 13"
Cohesion: 0.09
Nodes (29): active_state(), append_only_errors(), audit(), blob(), changes(), check_append_history(), check_reference(), digest() (+21 more)

### Community 14 - "Community 14"
Cohesion: 0.04
Nodes (46): runs-on, steps, timeout-minutes, BASE, GRAPHIFY_BACKEND, GRAPHIFY_QUERY_LOG_DISABLE, HEAD_BRANCH, PR_NUMBER (+38 more)

### Community 15 - "Community 15"
Cohesion: 0.06
Nodes (46): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, SHELTER_AUTH_PASSWORDS, SHELTER_MODEL_MODE, SHELTER_PHOTO_BUCKET (+38 more)

### Community 16 - "Community 16"
Cohesion: 0.04
Nodes (44): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, GEMINI_API_KEY (+36 more)

### Community 17 - "Community 17"
Cohesion: 0.05
Nodes (44): env, if, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group (+36 more)

### Community 18 - "Community 18"
Cohesion: 0.13
Nodes (31): ancestor(), cli(), config_payload(), created_seconds(), decide_deployment(), digest(), document_path(), evidence_path() (+23 more)

### Community 19 - "Community 19"
Cohesion: 0.10
Nodes (31): blocked(), dates(), encode_context(), followup(), has(), injection(), local_intent(), match_named_entities() (+23 more)

### Community 20 - "Community 20"
Cohesion: 0.07
Nodes (39): PageContext, readChatPageContext(), agentRequest(), AnimalAction, managerQuestions, newId(), origins, ShelterChat() (+31 more)

### Community 21 - "Community 21"
Cohesion: 0.11
Nodes (30): decode_context(), audit(), candidates(), Handover, ManualTask, migrate(), mount(), ack() (+22 more)

### Community 22 - "Community 22"
Cohesion: 0.08
Nodes (3): DiagnosticTest, ArchiveTest, Monday

### Community 23 - "Community 23"
Cohesion: 0.06
Nodes (39): runs-on, steps, strategy, timeout-minutes, jobs, isolated, paired-analysis, mode (+31 more)

### Community 25 - "Community 25"
Cohesion: 0.06
Nodes (37): runs-on, steps, timeout-minutes, GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, jobs, contract (+29 more)

### Community 26 - "Community 26"
Cohesion: 0.11
Nodes (31): AnimalForm(), defaults, consistencyKey, ConsistencySync(), encodePhoto(), ErrorText(), Fold(), message() (+23 more)

### Community 27 - "Community 27"
Cohesion: 0.05
Nodes (36): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, GEMINI_API_KEY (+28 more)

### Community 28 - "Community 28"
Cohesion: 0.12
Nodes (27): read_chat(), evaluate_workflows(), apply_action(), describe_edit(), draft(), dump(), migrate(), _migrate() (+19 more)

### Community 29 - "Community 29"
Cohesion: 0.11
Nodes (22): injury_observation(), matching_labels(), model_choice(), next_text(), SemanticClassification, validate_classification(), describe_next(), display_label() (+14 more)

### Community 30 - "Community 30"
Cohesion: 0.17
Nodes (25): migrate(), migrate(), migrate(), amend(), bind_origins(), digest(), dump(), exists() (+17 more)

### Community 31 - "Community 31"
Cohesion: 0.12
Nodes (23): build_preview(), protection(), withdrawal_replay(), _snapshot(), record_dependency(), build_withdrawal_plan(), child_decisions(), child_id() (+15 more)

### Community 32 - "Community 32"
Cohesion: 0.11
Nodes (24): AmendmentPhotos(), EvidencePhoto(), CameraCapture(), close(), select(), startCamera(), stopTracks(), takePhoto() (+16 more)

### Community 33 - "Community 33"
Cohesion: 0.15
Nodes (12): AttemptLedger, BudgetDenied, load_allocation(), unsigned(), verify_append_only(), authorized(), committed_ledger(), main() (+4 more)

### Community 34 - "Community 34"
Cohesion: 0.07
Nodes (31): runs-on, steps, run, defaults, runs-on, steps, jobs, backend (+23 more)

### Community 35 - "Community 35"
Cohesion: 0.08
Nodes (11): capture(), seed_workbench(), compare(), compare(), main(), ratio(), run(), compare() (+3 more)

### Community 38 - "Community 38"
Cohesion: 0.12
Nodes (24): validate(), fact(), field_snapshot(), acknowledge_amendment_notice(), amendment_notices(), add(), apply(), _date_plan() (+16 more)

### Community 39 - "Community 39"
Cohesion: 0.10
Nodes (3): collect(), guide(), WorkflowDialogueTests

### Community 41 - "Community 41"
Cohesion: 0.09
Nodes (27): devDependencies, autoprefixer@^10.4.0, postcss@^8.4.0, tailwindcss@^3.4.0, @types/react@^18.3.0, @types/react-dom@^18.3.0, typescript@^5.6.0, vite@^5.4.0 (+19 more)

### Community 42 - "Community 42"
Cohesion: 0.14
Nodes (14): allocate(), build(), describe(), family(), validate(), execute(), main(), run_new() (+6 more)

### Community 43 - "Community 43"
Cohesion: 0.11
Nodes (9): contextualize(), page_task(), PageContext, answer(), dispatch(), amendment_note(), empty_note(), current_edges() (+1 more)

### Community 44 - "Community 44"
Cohesion: 0.16
Nodes (20): evaluate(), apply_test(), conflict(), context_test(), date_test(), denied(), duplicate(), execute() (+12 more)

### Community 45 - "Community 45"
Cohesion: 0.14
Nodes (16): apply(), bind(), plan(), apply_replay(), apply_withdrawal_replay(), capture_effects(), downstream(), fact_review_preview() (+8 more)

### Community 46 - "Community 46"
Cohesion: 0.09
Nodes (21): CarePhotoHistory(), Thumbnail(), AmendmentInput, AmendmentNotice, AmendmentOptions, AuditFinding, CarePhoto, CareSummary (+13 more)

### Community 47 - "Community 47"
Cohesion: 0.17
Nodes (21): acknowledge(), active_report(), cancel_pending_task(), check_approval(), decide(), dump(), invalidate_requests(), notify_cancel() (+13 more)

### Community 48 - "Community 48"
Cohesion: 0.18
Nodes (10): acceptance_snapshot(), classifications(), clustered_interval(), compare(), reduction(), summarize(), timings(), validated_index() (+2 more)

### Community 49 - "Community 49"
Cohesion: 0.13
Nodes (4): RouteTests, V3HTTPTests, V4HTTPTests, VoidHTTPTests

### Community 50 - "Community 50"
Cohesion: 0.25
Nodes (6): events(), insert(), ReportHistoryTests, setup(), submit(), withdraw()

### Community 51 - "Community 51"
Cohesion: 0.17
Nodes (14): choices(), allowed(), result_code(), _canonical(), _clinical_date(), collect(), _owned(), parse_canonical() (+6 more)

### Community 53 - "Community 53"
Cohesion: 0.15
Nodes (13): handled(), FunctionSpec, IndexedTimeRole, local_comparison(), model_selection(), QueryTimeSelection, record_function(), resolve_function() (+5 more)

### Community 54 - "Community 54"
Cohesion: 0.24
Nodes (14): report_draft(), cancel_session(), clinical_hash(), confirm(), dump(), live_status(), load(), now() (+6 more)

### Community 56 - "Community 56"
Cohesion: 0.16
Nodes (9): migrate(), migrate(), migrate(), from_surgery(), migrate(), migrate(), migrate(), SharedMigrationTests (+1 more)

### Community 57 - "Community 57"
Cohesion: 0.21
Nodes (12): outcomes(), care_task_steps(), guide(), health_flow(), own_tasks(), reply(), role_denied(), select_target() (+4 more)

### Community 61 - "Community 61"
Cohesion: 0.19
Nodes (10): adjacentQuarterHourPairs(), DailyTimeline(), fmt(), minutes(), priorityColor(), Props, TimelineTask, TimeColumn (+2 more)

### Community 62 - "Community 62"
Cohesion: 0.13
Nodes (14): compilerOptions, allowImportingTsExtensions, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+6 more)

### Community 63 - "Community 63"
Cohesion: 0.27
Nodes (10): _availability(), _current(), _exists(), expand(), _instance(), _manual_or_report(), _order(), register() (+2 more)

### Community 64 - "Community 64"
Cohesion: 0.23
Nodes (8): _animal_plan(), _check_demo_animals(), digest(), _get_schema(), main(), _orphaned_report_followups(), reset(), _task_plan()

### Community 68 - "Community 68"
Cohesion: 0.17
Nodes (11): name, on, pull_request, push, workflow_dispatch, permissions, contents, branches (+3 more)

### Community 69 - "Community 69"
Cohesion: 0.29
Nodes (12): steps, steps, AGENT_BACKEND_DIR, steps, steps, env, if, name (+4 more)

### Community 70 - "Community 70"
Cohesion: 0.17
Nodes (11): jobs, paired-analysis, pilot, name, needs, runs-on, timeout-minutes, permissions (+3 more)

### Community 73 - "Community 73"
Cohesion: 0.29
Nodes (5): evaluate(), git(), inventory(), main(), DemoRosterTest

### Community 74 - "Community 74"
Cohesion: 0.18
Nodes (10): name, on, pull_request, push, permissions, contents, branches, paths-ignore (+2 more)

### Community 75 - "Community 75"
Cohesion: 0.18
Nodes (11): repetitions, run_real_gemini, workflow_dispatch, default, description, options, type, default (+3 more)

### Community 76 - "Community 76"
Cohesion: 0.18
Nodes (11): with, cache, cache-dependency-path, fetch-depth, if-no-files-found, name, node-version, path (+3 more)

### Community 77 - "Community 77"
Cohesion: 0.18
Nodes (10): if, needs, runs-on, timeout-minutes, jobs, frontend-build, name, permissions (+2 more)

### Community 78 - "Community 78"
Cohesion: 0.18
Nodes (11): tested_sha, on, pull_request, push, workflow_dispatch, branches, branches, default (+3 more)

### Community 79 - "Community 79"
Cohesion: 0.18
Nodes (11): with, cache, cache-dependency-path, fetch-depth, if-no-files-found, name, node-version, path (+3 more)

### Community 81 - "Community 81"
Cohesion: 0.20
Nodes (10): runs-on, run, defaults, runs-on, runs-on, jobs, backend, frontend (+2 more)

### Community 82 - "Community 82"
Cohesion: 0.33
Nodes (10): steps, steps, steps, steps, continue-on-error, if, name, run (+2 more)

### Community 83 - "Community 83"
Cohesion: 0.20
Nodes (10): with, if-no-files-found, merge-multiple, name, node-version, path, pattern, persist-credentials (+2 more)

### Community 84 - "Community 84"
Cohesion: 0.20
Nodes (10): with, if-no-files-found, merge-multiple, name, path, pattern, persist-credentials, python-version (+2 more)

### Community 85 - "Community 85"
Cohesion: 0.36
Nodes (7): AnimalList(), setHealth(), setQ(), setSpecies(), setStay(), setTask(), update()

### Community 86 - "Community 86"
Cohesion: 0.22
Nodes (9): runs-on, runs-on, timeout-minutes, jobs, budget-contract, fixed-baselines, visual, runs-on (+1 more)

### Community 87 - "Community 87"
Cohesion: 0.25
Nodes (9): runs-on, strategy, timeout-minutes, strategy, dry-run, commit, rows, fail-fast (+1 more)

### Community 88 - "Community 88"
Cohesion: 0.22
Nodes (9): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, SHELTER_AUTH_PASSWORDS, SHELTER_MODEL_MODE, SHELTER_PHOTO_BUCKET, SHELTER_REQUIRE_OBJECT_STORAGE, VITE_API_URL (+1 more)

### Community 90 - "Community 90"
Cohesion: 0.22
Nodes (8): buildCommand, main, git, deploymentEnabled, installCommand, outputDirectory, rewrites, $schema

### Community 91 - "Community 91"
Cohesion: 0.39
Nodes (4): advance_turn(), draft_decision(), Phase, transition()

### Community 92 - "Community 92"
Cohesion: 0.25
Nodes (8): CHATBOT_PILOT_REPORT, GEMINI_API_KEY, GOOGLE_API_KEY, LLM_DATA_APPROVED, LLM_ENABLED, LLM_MAX_REQUESTS_PER_DAY, LLM_MAX_REQUESTS_PER_MINUTE, env

### Community 93 - "Community 93"
Cohesion: 0.43
Nodes (8): steps, steps, steps, if, name, run, uses, working-directory

### Community 94 - "Community 94"
Cohesion: 0.25
Nodes (8): on, pull_request, push, workflow_dispatch, branches, paths-ignore, branches, paths-ignore

### Community 95 - "Community 95"
Cohesion: 0.25
Nodes (8): plan, base, gate_changed, head, runtime_changed, outputs, runs-on, timeout-minutes

### Community 97 - "Community 97"
Cohesion: 0.29
Nodes (5): _active(), record_submission(), record_withdrawal(), bind(), bind_report()

### Community 98 - "Community 98"
Cohesion: 0.29
Nodes (7): cancel-in-progress, group, real-gemini, concurrency, if, runs-on, timeout-minutes

### Community 99 - "Community 99"
Cohesion: 0.29
Nodes (7): mock-workflow, mode, runs-on, strategy, timeout-minutes, fail-fast, matrix

### Community 100 - "Community 100"
Cohesion: 0.43
Nodes (7): steps, steps, steps, id, name, run, uses

### Community 101 - "Community 101"
Cohesion: 0.38
Nodes (3): AmendmentContract, build_test(), test()

### Community 105 - "Community 105"
Cohesion: 0.40
Nodes (5): BEFORE, GH_TOKEN, HEAD, TESTED_SHA, env

### Community 106 - "Community 106"
Cohesion: 0.40
Nodes (5): if, needs, runs-on, timeout-minutes, evidence

### Community 109 - "Community 109"
Cohesion: 0.50
Nodes (4): AGENT_BACKEND_DIR, CHATBOT_TEST_GEMINI_API_KEY, RESEARCH_REPETITIONS, env

### Community 110 - "Community 110"
Cohesion: 0.50
Nodes (4): needs, runs-on, timeout-minutes, historical-analysis

## Knowledge Gaps
- **35 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DraftTests` connect `Community 24` to `Community 96`, `Community 66`, `Community 37`, `Community 112`, `Community 113`, `Community 114`, `Community 19`, `Community 22`, `Community 119`, `Community 120`?**
  _High betweenness centrality (0.080) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `mount()` (e.g. with `PhotoAnalysisInput` and `check_placement()`) actually correct?**
  _`mount()` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.06138975966562173 - nodes in this community are weakly interconnected._
- **Why does `RecoveryTests` connect `Community 36` to `Community 40`, `Community 8`, `Community 3`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.05658263305322129 - nodes in this community are weakly interconnected._
- **Why does `V3Tests` connect `Community 40` to `Community 3`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Should `Community 2` be split into smaller, more focused modules?**
  _Cohesion score 0.06424050632911392 - nodes in this community are weakly interconnected._