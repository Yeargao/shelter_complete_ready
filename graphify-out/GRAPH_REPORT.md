# Graph Report - shelter-graph-4mqll163  (2026-11-29)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 1719 nodes · 4243 edges · 80 communities (61 shown, 19 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 99 edges (avg confidence: 0.86)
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
- Community 69
- Community 70
- Community 71
- Community 72

## God Nodes (most connected - your core abstractions)
1. `DraftTests` - 65 edges
2. `mount()` - 59 edges
3. `chat()` - 50 edges
4. `WeeklyTests` - 43 edges
5. `connect()` - 36 edges
6. `ChatbotBrowserAcceptance` - 31 edges
7. `evaluate()` - 28 edges
8. `ask_single()` - 26 edges
9. `display_label()` - 25 edges
10. `DialogueTests` - 24 edges

## Surprising Connections (you probably didn't know these)
- `_workflow_evaluation()` --uses--> `Scenario`  [INFERRED]
  backend/agent_evaluation.py → tests/run_hybrid_scenarios.py
- `_workflow_evaluation()` --calls--> `run_case()`  [INFERRED]
  backend/agent_evaluation.py → tests/run_hybrid_scenarios.py
- `AgentInput` --uses--> `PageContext`  [INFERRED]
  backend/chat_agent.py → backend/chat_page_context.py
- `analyze_animal_photo()` --uses--> `PhotoAnalysisInput`  [INFERRED]
  backend/main.py → backend/photo_analysis.py
- `mount()` --uses--> `PhotoAnalysisInput`  [INFERRED]
  backend/weekly_schedule.py → backend/photo_analysis.py

## Import Cycles
- None detected.

## Communities (80 total, 19 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.06
Nodes (43): animal_needs(), stage2_counts(), stage2_evaluation(), dashboard_forecast(), scenario_margins(), _test_residuals(), _age_group(), animal_probabilities() (+35 more)

### Community 1 - "Community 1"
Cohesion: 0.08
Nodes (72): backend(), read(), save(), validate(), analyze(), analyze_input(), build_withdrawal_plan(), child_decisions() (+64 more)

### Community 3 - "Community 3"
Cohesion: 0.07
Nodes (5): ColdStartTests, ArchiveTest, MissingDueDateTests, DemoRosterTest, Monday

### Community 4 - "Community 4"
Cohesion: 0.05
Nodes (48): CHATBOT_PILOT_REPORT, GEMINI_API_KEY, GOOGLE_API_KEY, LLM_DATA_APPROVED, LLM_ENABLED, LLM_MAX_REQUESTS_PER_DAY, LLM_MAX_REQUESTS_PER_MINUTE, jobs (+40 more)

### Community 5 - "Community 5"
Cohesion: 0.10
Nodes (25): facts(), select(), summary(), migrate(), observation(), canonical(), config_id(), count_event() (+17 more)

### Community 6 - "Community 6"
Cohesion: 0.16
Nodes (5): WeeklyTests, available(), ask(), ask(), ask()

### Community 7 - "Community 7"
Cohesion: 0.09
Nodes (25): read_chat(), resolve(), blocked(), dates(), encode_context(), followup(), has(), injection() (+17 more)

### Community 8 - "Community 8"
Cohesion: 0.10
Nodes (30): choices(), matching_labels(), model_choice(), next_text(), SemanticClassification, validate_classification(), allowed(), describe_next() (+22 more)

### Community 9 - "Community 9"
Cohesion: 0.10
Nodes (8): _workflow_evaluation(), guard_rate(), metric(), pct(), score(), run_case(), Scenario, DialogueTests

### Community 10 - "Community 10"
Cohesion: 0.05
Nodes (41): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, GEMINI_API_KEY (+33 more)

### Community 11 - "Community 11"
Cohesion: 0.09
Nodes (11): fixture(), main(), estimate(), main(), migrate(), SemanticClassificationTests, inspect(), apply() (+3 more)

### Community 12 - "Community 12"
Cohesion: 0.11
Nodes (30): decode_context(), audit(), candidates(), Handover, ManualTask, migrate(), mount(), ack() (+22 more)

### Community 13 - "Community 13"
Cohesion: 0.07
Nodes (35): readChatPageContext(), agentRequest(), AnimalAction, managerQuestions, newId(), origins, ShelterChat(), confirm() (+27 more)

### Community 14 - "Community 14"
Cohesion: 0.06
Nodes (37): env, if, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group (+29 more)

### Community 15 - "Community 15"
Cohesion: 0.10
Nodes (24): priorityName, ScheduleCalendar(), gridOffset(), slotHeight(), taskEnd(), ScheduleColumn, addDays(), gridTime() (+16 more)

### Community 16 - "Community 16"
Cohesion: 0.18
Nodes (6): turn(), ChatbotBrowserAcceptance, decide(), login(), reports(), send()

### Community 17 - "Community 17"
Cohesion: 0.06
Nodes (35): runs-on, steps, strategy, timeout-minutes, jobs, isolated, paired-analysis, mode (+27 more)

### Community 18 - "Community 18"
Cohesion: 0.13
Nodes (25): evaluate_workflows(), apply_action(), describe_edit(), draft(), dump(), migrate(), _migrate(), mount() (+17 more)

### Community 19 - "Community 19"
Cohesion: 0.15
Nodes (12): AttemptLedger, BudgetDenied, load_allocation(), unsigned(), verify_append_only(), authorized(), committed_ledger(), main() (+4 more)

### Community 20 - "Community 20"
Cohesion: 0.11
Nodes (24): AnimalForm(), defaults, CarePhotoHistory(), Thumbnail(), AnimalDetail(), healthLabel(), tri(), api (+16 more)

### Community 21 - "Community 21"
Cohesion: 0.07
Nodes (30): runs-on, steps, run, defaults, runs-on, steps, jobs, backend (+22 more)

### Community 22 - "Community 22"
Cohesion: 0.13
Nodes (18): audit(), clip_model(), clip_vector(), cosine(), image_signature(), mount(), manager(), photos() (+10 more)

### Community 23 - "Community 23"
Cohesion: 0.16
Nodes (20): evaluate(), apply_test(), conflict(), context_test(), date_test(), denied(), duplicate(), execute() (+12 more)

### Community 24 - "Community 24"
Cohesion: 0.16
Nodes (10): acceptance_snapshot(), classifications(), clustered_interval(), compare(), reduction(), summarize(), timings(), validated_index() (+2 more)

### Community 25 - "Community 25"
Cohesion: 0.12
Nodes (13): analyze_animal_photo(), auth_guard(), change_task(), healthz(), login(), LoginInput, model_availability(), month_after() (+5 more)

### Community 26 - "Community 26"
Cohesion: 0.16
Nodes (11): fingerprint_database(), graph_fixture(), main(), allocate(), build(), describe(), family(), validate() (+3 more)

### Community 27 - "Community 27"
Cohesion: 0.16
Nodes (20): animal(), animal_deworming(), animal_stays(), animal_vaccinations(), AnimalInput, animals(), build_tasks(), connect() (+12 more)

### Community 28 - "Community 28"
Cohesion: 0.15
Nodes (10): App(), links, ConsistencySync(), queryClient, AgentEvaluation(), careFlows, Evaluation, Metric (+2 more)

### Community 29 - "Community 29"
Cohesion: 0.15
Nodes (17): CameraCapture(), close(), select(), startCamera(), stopTracks(), takePhoto(), cameraError(), photoFile() (+9 more)

### Community 30 - "Community 30"
Cohesion: 0.12
Nodes (15): AnimalExitInput, AnimalReadmitInput, batch_reassign(), BatchRequest, create_profile(), exit_animal(), optimize_week_alias(), ProfileInput (+7 more)

### Community 31 - "Community 31"
Cohesion: 0.19
Nodes (19): consistencyKey, encodePhoto(), ErrorText(), Fold(), message(), PhotoComparison(), QualityPanel(), Recommendation (+11 more)

### Community 33 - "Community 33"
Cohesion: 0.14
Nodes (7): contextualize(), page_task(), PageContext, answer(), Observation, PhotoAnalysisInput, reachable()

### Community 34 - "Community 34"
Cohesion: 0.24
Nodes (14): report_draft(), cancel_session(), clinical_hash(), confirm(), dump(), live_status(), load(), now() (+6 more)

### Community 35 - "Community 35"
Cohesion: 0.20
Nodes (9): aiGuidance(), guidance, LlmUsage(), statusLabels, ResourceOverview(), ErrorView(), Loading(), MockFlag() (+1 more)

### Community 36 - "Community 36"
Cohesion: 0.20
Nodes (13): outcomes(), care_task_steps(), guide(), health_flow(), own_tasks(), reply(), role_denied(), select_target() (+5 more)

### Community 37 - "Community 37"
Cohesion: 0.15
Nodes (17): adoption(), assess(), batch_health(), features_for(), forecast(), gender(), get_adoption_model(), get_health_model() (+9 more)

### Community 39 - "Community 39"
Cohesion: 0.19
Nodes (10): adjacentQuarterHourPairs(), DailyTimeline(), fmt(), minutes(), priorityColor(), Props, TimelineTask, TimeColumn (+2 more)

### Community 40 - "Community 40"
Cohesion: 0.25
Nodes (7): compact_indexes(), eligible(), git(), main(), write_json(), migrate_matrix(), python_in()

### Community 41 - "Community 41"
Cohesion: 0.23
Nodes (8): _animal_plan(), _check_demo_animals(), digest(), _get_schema(), main(), _orphaned_report_followups(), reset(), _task_plan()

### Community 44 - "Community 44"
Cohesion: 0.33
Nodes (13): allocate(), effective_capacity(), find_slot(), quarter(), quarter_time(), _reassign_in_tx(), scheduling_priority_weight(), shift_break_windows() (+5 more)

### Community 45 - "Community 45"
Cohesion: 0.22
Nodes (13): steps, AGENT_BACKEND_DIR, CHATBOT_TEST_GEMINI_API_KEY, RESEARCH_REPETITIONS, steps, steps, continue-on-error, env (+5 more)

### Community 46 - "Community 46"
Cohesion: 0.18
Nodes (3): capture(), compare(), replay_font_assets()

### Community 47 - "Community 47"
Cohesion: 0.42
Nodes (11): Adoption(), Card(), EvaluationPage(), Health(), Metric, number(), Occupancy(), percent() (+3 more)

### Community 48 - "Community 48"
Cohesion: 0.29
Nodes (12): steps, steps, AGENT_BACKEND_DIR, steps, steps, env, if, name (+4 more)

### Community 49 - "Community 49"
Cohesion: 0.17
Nodes (12): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, SHELTER_AUTH_PASSWORDS, SHELTER_MODEL_MODE, SHELTER_PHOTO_BUCKET, SHELTER_REQUIRE_OBJECT_STORAGE, VITE_API_URL (+4 more)

### Community 50 - "Community 50"
Cohesion: 0.18
Nodes (10): name, on, pull_request, push, permissions, contents, branches, paths (+2 more)

### Community 51 - "Community 51"
Cohesion: 0.18
Nodes (11): repetitions, run_real_gemini, workflow_dispatch, default, description, options, type, default (+3 more)

### Community 52 - "Community 52"
Cohesion: 0.18
Nodes (11): with, cache, cache-dependency-path, fetch-depth, if-no-files-found, name, node-version, path (+3 more)

### Community 53 - "Community 53"
Cohesion: 0.20
Nodes (10): runs-on, runs-on, timeout-minutes, needs, runs-on, timeout-minutes, jobs, budget-contract (+2 more)

### Community 54 - "Community 54"
Cohesion: 0.20
Nodes (10): with, if-no-files-found, merge-multiple, name, node-version, path, pattern, persist-credentials (+2 more)

### Community 55 - "Community 55"
Cohesion: 0.25
Nodes (7): needs_forecast(), reconcile_completed_followups(), resource_totals(), ResourceRequest, resources(), _resources_locked(), schedule_fixed()

### Community 56 - "Community 56"
Cohesion: 0.22
Nodes (8): name, on, pull_request, workflow_dispatch, permissions, contents, branches, paths

### Community 57 - "Community 57"
Cohesion: 0.25
Nodes (9): strategy, runs-on, strategy, timeout-minutes, fixed-baselines, commit, rows, fail-fast (+1 more)

### Community 58 - "Community 58"
Cohesion: 0.33
Nodes (5): main(), missing_capabilities(), summarize(), provider(), simulated_provider()

### Community 60 - "Community 60"
Cohesion: 0.39
Nodes (4): advance_turn(), draft_decision(), Phase, transition()

### Community 61 - "Community 61"
Cohesion: 0.25
Nodes (6): demo_reset_a(), demo_snapshot(), DemoResetRequest, main(), reset_demo_tasks(), TestTaskDemoReset

### Community 62 - "Community 62"
Cohesion: 0.39
Nodes (5): PageContext, useChatPageContext(), healthGroupTitle, healthTaskLabels, reportText()

### Community 63 - "Community 63"
Cohesion: 0.25
Nodes (8): runs-on, run, defaults, runs-on, jobs, backend, frontend, working-directory

### Community 65 - "Community 65"
Cohesion: 0.52
Nodes (7): AnimalList(), setHealth(), setQ(), setSpecies(), setStay(), setTask(), update()

### Community 66 - "Community 66"
Cohesion: 0.29
Nodes (7): cancel-in-progress, group, real-gemini, concurrency, if, runs-on, timeout-minutes

### Community 71 - "Community 71"
Cohesion: 0.50
Nodes (4): put(), add_staff(), edit_staff(), StaffInput

## Knowledge Gaps
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DraftTests` connect `Community 2` to `Community 3`, `Community 7`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `mount()` (e.g. with `PhotoAnalysisInput` and `check_placement()`) actually correct?**
  _`mount()` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.060828680575962385 - nodes in this community are weakly interconnected._
- **Why does `WeeklyTests` connect `Community 6` to `Community 3`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `chat()` (e.g. with `send()` and `resource_totals()`) actually correct?**
  _`chat()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.07789678675754626 - nodes in this community are weakly interconnected._
- **Why does `mount()` connect `Community 1` to `Community 33`, `Community 5`, `Community 8`, `Community 12`, `Community 18`, `Community 25`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._