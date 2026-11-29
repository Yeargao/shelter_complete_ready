# Graph Report - shelter-graph-domovoxy  (2026-11-29)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 2051 nodes · 4882 edges · 88 communities (68 shown, 20 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 112 edges (avg confidence: 0.86)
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
- Community 78
- Community 79
- Community 80

## God Nodes (most connected - your core abstractions)
1. `DraftTests` - 81 edges
2. `mount()` - 59 edges
3. `chat()` - 56 edges
4. `WeeklyTests` - 43 edges
5. `ChatbotBrowserAcceptance` - 37 edges
6. `connect()` - 36 edges
7. `DialogueTests` - 29 edges
8. `evaluate()` - 28 edges
9. `ask_single()` - 27 edges
10. `display_label()` - 25 edges

## Surprising Connections (you probably didn't know these)
- `run_case()` --indirect_call--> `fixture()`  [INFERRED]
  tests/run_natural_language_candidate.py → backend/agent_evaluation.py
- `_workflow_evaluation()` --uses--> `Scenario`  [INFERRED]
  backend/agent_evaluation.py → tests/run_hybrid_scenarios.py
- `analyze_animal_photo()` --uses--> `PhotoAnalysisInput`  [INFERRED]
  backend/main.py → backend/photo_analysis.py
- `AgentInput` --uses--> `PageContext`  [INFERRED]
  backend/chat_agent.py → backend/chat_page_context.py
- `main()` --uses--> `DialogueTests`  [INFERRED]
  tests/generate_runtime_contract.py → tests/test_agent_live_api.py

## Import Cycles
- None detected.

## Communities (88 total, 20 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.06
Nodes (76): backend(), read(), save(), validate(), answer(), analyze(), analyze_input(), Observation (+68 more)

### Community 2 - "Community 2"
Cohesion: 0.06
Nodes (40): dashboard_forecast(), scenario_margins(), _test_residuals(), _age_group(), animal_probabilities(), _conditional_survival(), count_models(), daily_training() (+32 more)

### Community 3 - "Community 3"
Cohesion: 0.05
Nodes (39): audit(), clip_model(), clip_vector(), cosine(), image_signature(), mount(), manager(), photos() (+31 more)

### Community 4 - "Community 4"
Cohesion: 0.08
Nodes (33): read_chat(), handled(), resolve(), blocked(), encode_context(), followup(), has(), local_intent() (+25 more)

### Community 5 - "Community 5"
Cohesion: 0.05
Nodes (48): CHATBOT_PILOT_REPORT, GEMINI_API_KEY, GOOGLE_API_KEY, LLM_DATA_APPROVED, LLM_ENABLED, LLM_MAX_REQUESTS_PER_DAY, LLM_MAX_REQUESTS_PER_MINUTE, jobs (+40 more)

### Community 6 - "Community 6"
Cohesion: 0.16
Nodes (5): WeeklyTests, available(), ask(), ask(), ask()

### Community 7 - "Community 7"
Cohesion: 0.06
Nodes (42): lucide-react@^0.468.0, PageContext, readChatPageContext(), agentRequest(), AnimalAction, managerQuestions, newId(), origins (+34 more)

### Community 8 - "Community 8"
Cohesion: 0.09
Nodes (10): _workflow_evaluation(), guard_rate(), metric(), pct(), score(), graph_fixture(), main(), run_case() (+2 more)

### Community 9 - "Community 9"
Cohesion: 0.10
Nodes (33): dates(), decode_context(), audit(), candidates(), Check, Command, Handover, ManualTask (+25 more)

### Community 10 - "Community 10"
Cohesion: 0.09
Nodes (3): ArchiveTest, MissingDueDateTests, Monday

### Community 11 - "Community 11"
Cohesion: 0.09
Nodes (34): AnimalForm(), defaults, CarePhotoHistory(), Thumbnail(), useChatPageContext(), Photo(), TaskPhotos(), AnimalCreate() (+26 more)

### Community 12 - "Community 12"
Cohesion: 0.15
Nodes (6): turn(), ChatbotBrowserAcceptance, decide(), login(), reports(), send()

### Community 13 - "Community 13"
Cohesion: 0.06
Nodes (40): dependencies, clsx@^2.1.1, @radix-ui/react-slot@^1.1.0, react@^18.3.1, react-dom@^18.3.1, react-router-dom@^6.28.0, recharts@^2.15.0, tailwind-merge@^2.5.0 (+32 more)

### Community 14 - "Community 14"
Cohesion: 0.05
Nodes (41): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, GEMINI_API_KEY (+33 more)

### Community 15 - "Community 15"
Cohesion: 0.10
Nodes (29): evaluate_workflows(), apply_action(), describe_edit(), draft(), dump(), migrate(), _migrate(), mount() (+21 more)

### Community 16 - "Community 16"
Cohesion: 0.09
Nodes (15): inspect(), capture(), compare(), compare(), load_candidate(), drafts(), main(), observed_function() (+7 more)

### Community 17 - "Community 17"
Cohesion: 0.06
Nodes (39): env, if, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group (+31 more)

### Community 18 - "Community 18"
Cohesion: 0.10
Nodes (14): compact_indexes(), git(), main(), module_indexes(), source_leads(), write_json(), fingerprint(), main() (+6 more)

### Community 19 - "Community 19"
Cohesion: 0.10
Nodes (9): main(), estimate(), main(), migrate(), apply(), download(), main(), main() (+1 more)

### Community 20 - "Community 20"
Cohesion: 0.06
Nodes (35): runs-on, steps, strategy, timeout-minutes, jobs, isolated, paired-analysis, mode (+27 more)

### Community 21 - "Community 21"
Cohesion: 0.06
Nodes (35): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, SHELTER_AUTH_PASSWORDS, SHELTER_MODEL_MODE, SHELTER_PHOTO_BUCKET, SHELTER_REQUIRE_OBJECT_STORAGE, VITE_API_URL (+27 more)

### Community 22 - "Community 22"
Cohesion: 0.06
Nodes (33): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, GEMINI_API_KEY (+25 more)

### Community 23 - "Community 23"
Cohesion: 0.15
Nodes (12): AttemptLedger, BudgetDenied, load_allocation(), unsigned(), verify_append_only(), authorized(), committed_ledger(), main() (+4 more)

### Community 24 - "Community 24"
Cohesion: 0.12
Nodes (23): choices(), matching_labels(), model_choice(), next_text(), SemanticClassification, validate_classification(), allowed(), describe_next() (+15 more)

### Community 25 - "Community 25"
Cohesion: 0.07
Nodes (30): runs-on, steps, run, defaults, runs-on, steps, jobs, backend (+22 more)

### Community 26 - "Community 26"
Cohesion: 0.07
Nodes (29): runs-on, steps, timeout-minutes, BASE, HEAD_BRANCH, PR_NUMBER, jobs, consistency (+21 more)

### Community 27 - "Community 27"
Cohesion: 0.13
Nodes (21): adoption(), assess(), auth_guard(), batch_health(), gender(), get_adoption_model(), get_health_model(), health_features() (+13 more)

### Community 28 - "Community 28"
Cohesion: 0.14
Nodes (19): active_state(), append_only_errors(), audit(), blob(), changes(), check_append_history(), check_reference(), digest() (+11 more)

### Community 29 - "Community 29"
Cohesion: 0.12
Nodes (16): priorityName, ScheduleCalendar(), gridOffset(), slotHeight(), taskEnd(), ScheduleColumn, addDays(), gridTime() (+8 more)

### Community 30 - "Community 30"
Cohesion: 0.16
Nodes (20): evaluate(), apply_test(), conflict(), context_test(), date_test(), denied(), duplicate(), execute() (+12 more)

### Community 31 - "Community 31"
Cohesion: 0.11
Nodes (16): App(), links, pageLabel(), staffLinks, queryClient, AgentEvaluation(), careFlows, Evaluation (+8 more)

### Community 32 - "Community 32"
Cohesion: 0.14
Nodes (18): CameraCapture(), close(), select(), startCamera(), stopTracks(), takePhoto(), cameraError(), photoFile() (+10 more)

### Community 33 - "Community 33"
Cohesion: 0.17
Nodes (10): acceptance_snapshot(), classifications(), clustered_interval(), compare(), reduction(), summarize(), timings(), validated_index() (+2 more)

### Community 34 - "Community 34"
Cohesion: 0.14
Nodes (15): adjacentQuarterHourPairs(), DailyTimeline(), fmt(), minutes(), priorityColor(), Props, TimelineTask, displayTaskLabel() (+7 more)

### Community 35 - "Community 35"
Cohesion: 0.20
Nodes (12): aiGuidance(), guidance, LlmUsage(), statusLabels, ResourceOverview(), ErrorView(), Loading(), MockFlag() (+4 more)

### Community 36 - "Community 36"
Cohesion: 0.19
Nodes (19): consistencyKey, ConsistencySync(), encodePhoto(), ErrorText(), Fold(), message(), PhotoComparison(), QualityPanel() (+11 more)

### Community 37 - "Community 37"
Cohesion: 0.17
Nodes (11): fingerprint_database(), allocate(), build(), describe(), family(), validate(), main(), missing_capabilities() (+3 more)

### Community 40 - "Community 40"
Cohesion: 0.22
Nodes (15): report_draft(), cancel_session(), clinical_hash(), confirm(), dump(), live_status(), load(), migrate() (+7 more)

### Community 41 - "Community 41"
Cohesion: 0.17
Nodes (16): animal_deworming(), animal_stays(), animal_vaccinations(), AnimalInput, connect(), create_animal(), create_profile(), delete_profile() (+8 more)

### Community 42 - "Community 42"
Cohesion: 0.14
Nodes (12): AnimalExitInput, AnimalReadmitInput, batch_reassign(), BatchRequest, exit_animal(), health_assess(), optimize_week_alias(), ReassignRequest (+4 more)

### Community 44 - "Community 44"
Cohesion: 0.27
Nodes (9): dirty_sources(), eligible(), git(), main(), manifest(), query(), read_source(), record_usage() (+1 more)

### Community 45 - "Community 45"
Cohesion: 0.25
Nodes (11): outcomes(), care_task_steps(), guide(), health_flow(), own_tasks(), reply(), role_denied(), select_target() (+3 more)

### Community 46 - "Community 46"
Cohesion: 0.13
Nodes (14): compilerOptions, allowImportingTsExtensions, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+6 more)

### Community 47 - "Community 47"
Cohesion: 0.29
Nodes (14): put(), add_staff(), allocate(), edit_staff(), effective_capacity(), find_slot(), quarter(), quarter_time() (+6 more)

### Community 48 - "Community 48"
Cohesion: 0.16
Nodes (3): page_task(), PageContext, reachable()

### Community 49 - "Community 49"
Cohesion: 0.23
Nodes (8): _animal_plan(), _check_demo_animals(), digest(), _get_schema(), main(), _orphaned_report_followups(), reset(), _task_plan()

### Community 52 - "Community 52"
Cohesion: 0.17
Nodes (10): analyze_animal_photo(), change_task(), month_after(), queue_followup(), reconcile_completed_followups(), staff(), staff_assignments(), eligible_slot() (+2 more)

### Community 53 - "Community 53"
Cohesion: 0.18
Nodes (11): animal(), animal_needs(), evaluation(), features_for(), forecast(), needs_forecast(), profiles(), resource_totals() (+3 more)

### Community 54 - "Community 54"
Cohesion: 0.22
Nodes (13): steps, AGENT_BACKEND_DIR, CHATBOT_TEST_GEMINI_API_KEY, RESEARCH_REPETITIONS, steps, steps, continue-on-error, env (+5 more)

### Community 55 - "Community 55"
Cohesion: 0.24
Nodes (5): fixture(), migrate(), migrate(), SemanticClassificationTests, migrate_schema()

### Community 56 - "Community 56"
Cohesion: 0.42
Nodes (11): Adoption(), Card(), EvaluationPage(), Health(), Metric, number(), Occupancy(), percent() (+3 more)

### Community 57 - "Community 57"
Cohesion: 0.29
Nodes (12): steps, steps, AGENT_BACKEND_DIR, steps, steps, env, if, name (+4 more)

### Community 58 - "Community 58"
Cohesion: 0.17
Nodes (12): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, SHELTER_AUTH_PASSWORDS, SHELTER_MODEL_MODE, SHELTER_PHOTO_BUCKET, SHELTER_REQUIRE_OBJECT_STORAGE, VITE_API_URL (+4 more)

### Community 59 - "Community 59"
Cohesion: 0.18
Nodes (10): name, on, pull_request, push, permissions, contents, branches, paths (+2 more)

### Community 60 - "Community 60"
Cohesion: 0.18
Nodes (11): repetitions, run_real_gemini, workflow_dispatch, default, description, options, type, default (+3 more)

### Community 61 - "Community 61"
Cohesion: 0.18
Nodes (11): with, cache, cache-dependency-path, fetch-depth, if-no-files-found, name, node-version, path (+3 more)

### Community 62 - "Community 62"
Cohesion: 0.20
Nodes (10): runs-on, runs-on, timeout-minutes, needs, runs-on, timeout-minutes, jobs, budget-contract (+2 more)

### Community 63 - "Community 63"
Cohesion: 0.20
Nodes (10): with, if-no-files-found, merge-multiple, name, node-version, path, pattern, persist-credentials (+2 more)

### Community 65 - "Community 65"
Cohesion: 0.42
Nodes (6): day_range(), execute(), hours(), overlap(), period_bounds(), staff_metrics()

### Community 66 - "Community 66"
Cohesion: 0.28
Nodes (9): animals(), build_tasks(), exited_animals(), list_tasks(), ResourceRequest, resources(), _resources_locked(), row() (+1 more)

### Community 67 - "Community 67"
Cohesion: 0.22
Nodes (8): name, on, pull_request, workflow_dispatch, permissions, contents, branches, paths

### Community 68 - "Community 68"
Cohesion: 0.25
Nodes (9): strategy, runs-on, strategy, timeout-minutes, fixed-baselines, commit, rows, fail-fast (+1 more)

### Community 70 - "Community 70"
Cohesion: 0.39
Nodes (4): advance_turn(), draft_decision(), Phase, transition()

### Community 71 - "Community 71"
Cohesion: 0.25
Nodes (8): runs-on, run, defaults, runs-on, jobs, backend, frontend, working-directory

### Community 72 - "Community 72"
Cohesion: 0.29
Nodes (5): demo_reset_a(), demo_snapshot(), DemoResetRequest, reset_demo_tasks(), TestTaskDemoReset

### Community 74 - "Community 74"
Cohesion: 0.29
Nodes (7): cancel-in-progress, group, real-gemini, concurrency, if, runs-on, timeout-minutes

### Community 75 - "Community 75"
Cohesion: 0.47
Nodes (3): main(), ratio(), run()

### Community 76 - "Community 76"
Cohesion: 0.33
Nodes (5): buildCommand, installCommand, outputDirectory, rewrites, $schema

## Knowledge Gaps
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DraftTests` connect `Community 1` to `Community 10`, `Community 15`?**
  _High betweenness centrality (0.063) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `mount()` (e.g. with `PhotoAnalysisInput` and `check_placement()`) actually correct?**
  _`mount()` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.058848797250859106 - nodes in this community are weakly interconnected._
- **Why does `WeeklyTests` connect `Community 6` to `Community 10`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `chat()` (e.g. with `send()` and `resource_totals()`) actually correct?**
  _`chat()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.050042955326460484 - nodes in this community are weakly interconnected._
- **Why does `mount()` connect `Community 0` to `Community 3`, `Community 9`, `Community 15`, `Community 55`, `Community 24`, `Community 27`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._