# Graph Report - shelter-graph-36x3dlea  (2026-12-05)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 4473 nodes · 10866 edges · 201 communities (139 shown, 62 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 464 edges (avg confidence: 0.86)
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
- Community 145
- Community 146
- Community 147
- Community 148
- Community 149
- Community 150
- Community 151
- Community 152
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
- Community 176
- Community 177
- Community 178
- Community 179
- Community 180
- Community 181
- Community 182
- Community 183
- Community 184
- Community 187
- Community 189
- Community 196
- Community 197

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
- `run()` --uses--> `EmbeddingSpec`  [INFERRED]
  tests/bifor_browser_fixture.py → backend/bifor_retrieval.py
- `main()` --uses--> `EmbeddingSpec`  [INFERRED]
  tests/bifor_low_memory_parity.py → backend/bifor_retrieval.py

## Import Cycles
- None detected.

## Communities (201 total, 62 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.04
Nodes (7): ImportTests, ArchiveTest, MissingDueDateTests, RecoveryPropertiesUnavailable, FunctionRegistryTests, DemoRosterTest, Monday

### Community 1 - "Community 1"
Cohesion: 0.05
Nodes (83): add_staff(), adoption_source_ids(), allocate(), analyze_animal_photo(), animal(), animal_deworming(), animal_display_row(), animal_stays() (+75 more)

### Community 2 - "Community 2"
Cohesion: 0.06
Nodes (52): Gallery, load_gallery(), snapshot(), CheckInput, ConfirmInput, isolated_enabled(), load_model(), manager() (+44 more)

### Community 3 - "Community 3"
Cohesion: 0.05
Nodes (26): enabled(), validate_answers(), load_service(), load_showcase_predictor(), load_speed_service(), questionnaire(), RecommendationInput, recommendations() (+18 more)

### Community 4 - "Community 4"
Cohesion: 0.08
Nodes (10): turn(), ChatbotBrowserAcceptance, decide(), login(), reports(), send(), save(), assignment() (+2 more)

### Community 5 - "Community 5"
Cohesion: 0.05
Nodes (26): migrate(), cancel_pending_task(), migrate(), prior_operation(), migrate(), migrate(), migrate(), migrate() (+18 more)

### Community 6 - "Community 6"
Cohesion: 0.06
Nodes (23): fixture(), backend(), save(), migrate(), SemanticClassificationTests, diagnose(), source_evidence(), main() (+15 more)

### Community 7 - "Community 7"
Cohesion: 0.06
Nodes (4): current_edges(), reachable(), RecoveryTests, V3Tests

### Community 9 - "Community 9"
Cohesion: 0.09
Nodes (32): ancestor(), cli(), config_payload(), created_seconds(), decide_deployment(), digest(), document_path(), evidence_path() (+24 more)

### Community 10 - "Community 10"
Cohesion: 0.11
Nodes (7): OwnerBootstrapShadowTest, commit(), worker(), worker(), rotate(), commit(), commit()

### Community 11 - "Community 11"
Cohesion: 0.05
Nodes (49): EmployeeEditorDialog(), LeaveEditor(), Photo(), TaskPhotos(), hours(), impactRules, ImpactSummary(), SettingInput (+41 more)

### Community 12 - "Community 12"
Cohesion: 0.08
Nodes (4): AggregateProjectionTests, V4Tests, IndependentDoseTests, ClinicalScopeTests

### Community 13 - "Community 13"
Cohesion: 0.08
Nodes (14): _workflow_evaluation(), guard_rate(), metric(), pct(), score(), fingerprint_database(), graph_fixture(), main() (+6 more)

### Community 14 - "Community 14"
Cohesion: 0.08
Nodes (38): audit(), clip_model(), clip_vector(), cosine(), image_signature(), mount(), manager(), photos() (+30 more)

### Community 15 - "Community 15"
Cohesion: 0.11
Nodes (10): candidate(), ControlTests, daily_limit(), earliest_allows(), eligible(), HTTPException, placement(), shift() (+2 more)

### Community 16 - "Community 16"
Cohesion: 0.08
Nodes (32): App(), links, pageLabel(), staffLinks, aiGuidance(), guidance, CarePhotoHistory(), Thumbnail() (+24 more)

### Community 17 - "Community 17"
Cohesion: 0.08
Nodes (32): read_chat(), asserted_execution(), injury_observation(), matching_labels(), explicit_report_task_ids(), chat(), normalize_date(), parse_edit() (+24 more)

### Community 18 - "Community 18"
Cohesion: 0.06
Nodes (28): priorityName, ScheduleCalendar(), gridOffset(), slotHeight(), taskEnd(), ScheduleColumn, gridTime(), lunchBreak (+20 more)

### Community 19 - "Community 19"
Cohesion: 0.07
Nodes (3): preview(), projection(), snapshot()

### Community 20 - "Community 20"
Cohesion: 0.04
Nodes (48): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, SHELTER_AUTH_PASSWORDS, SHELTER_BIFOR_BROWSER_FIXTURE, SHELTER_BIFOR_ENABLED, SHELTER_BIFOR_ISOLATED_ACK, SHELTER_MODEL_MODE (+40 more)

### Community 21 - "Community 21"
Cohesion: 0.08
Nodes (23): main(), evaluate(), git(), inventory(), main(), main(), resolve_schema(), validate_endpoints() (+15 more)

### Community 22 - "Community 22"
Cohesion: 0.09
Nodes (35): choices(), model_choice(), next_text(), SemanticClassification, validate_classification(), display_label(), result_title(), handled() (+27 more)

### Community 23 - "Community 23"
Cohesion: 0.10
Nodes (37): evaluate(), apply_test(), conflict(), context_test(), date_test(), denied(), duplicate(), execute() (+29 more)

### Community 24 - "Community 24"
Cohesion: 0.05
Nodes (45): env, if, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group (+37 more)

### Community 25 - "Community 25"
Cohesion: 0.06
Nodes (45): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, SHELTER_AUTH_PASSWORDS, SHELTER_MODEL_MODE, SHELTER_PHOTO_BUCKET (+37 more)

### Community 26 - "Community 26"
Cohesion: 0.04
Nodes (44): ADOPTION_EXPERIMENTAL_ENABLED, ADOPTION_SHOWCASE_ENABLED, ADOPTION_SHOWCASE_ISOLATED_ACK, GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, OMP_NUM_THREADS, SHELTER_AUTH_PASSWORDS (+36 more)

### Community 27 - "Community 27"
Cohesion: 0.11
Nodes (29): apply_lifecycle_link_batch(), _apply_lifecycle_link_repair(), _batch_decode(), _batch_finish(), _batch_identity(), _batch_recover(), _batch_replace(), final_errors() (+21 more)

### Community 28 - "Community 28"
Cohesion: 0.09
Nodes (6): GovernanceTest, candidate(), legacy(), OwnerOperationalPlanTest, tree(), AnnualTests

### Community 29 - "Community 29"
Cohesion: 0.05
Nodes (43): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, GEMINI_API_KEY (+35 more)

### Community 30 - "Community 30"
Cohesion: 0.05
Nodes (43): runs-on, steps, timeout-minutes, BASE, GRAPHIFY_BACKEND, GRAPHIFY_QUERY_LOG_DISABLE, HEAD_BRANCH, PR_NUMBER (+35 more)

### Community 31 - "Community 31"
Cohesion: 0.11
Nodes (32): decode_context(), audit(), candidates(), Check, Command, Handover, ManualTask, migrate() (+24 more)

### Community 32 - "Community 32"
Cohesion: 0.11
Nodes (40): read(), amendment_photo(), mount(), animal_photos(), audit_task(), authorized_chat_origin(), cancel_chat_preview(), check_placement() (+32 more)

### Community 33 - "Community 33"
Cohesion: 0.08
Nodes (18): _encode(), _hash(), migrate(), verify(), run(), load_candidate(), compare_parameters(), final_parameters() (+10 more)

### Community 35 - "Community 35"
Cohesion: 0.11
Nodes (17): profile(), archive_digest(), build_manifest(), digest(), inspect_archive(), identity_order(), order(), main() (+9 more)

### Community 36 - "Community 36"
Cohesion: 0.07
Nodes (36): dependencies, lucide-react@^0.468.0, react@^18.3.1, react-dom@^18.3.1, react-router-dom@^6.28.0, @tanstack/react-query@^5.59.0, devDependencies, autoprefixer@^10.4.0 (+28 more)

### Community 37 - "Community 37"
Cohesion: 0.11
Nodes (25): AmendmentCard(), AmendmentPhotos(), EvidencePhoto(), useChatPageContext(), addDays(), Fold(), QualityPanel(), useStored() (+17 more)

### Community 38 - "Community 38"
Cohesion: 0.06
Nodes (38): runs-on, steps, strategy, timeout-minutes, jobs, isolated, paired-analysis, mode (+30 more)

### Community 39 - "Community 39"
Cohesion: 0.08
Nodes (34): photoFile(), consistencyKey, ConsistencySync(), encodePhoto(), ErrorText(), message(), PhotoComparison(), Recommendation (+26 more)

### Community 40 - "Community 40"
Cohesion: 0.06
Nodes (37): runs-on, steps, timeout-minutes, GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, jobs, contract (+29 more)

### Community 41 - "Community 41"
Cohesion: 0.08
Nodes (3): WeeklyTests, write(), commit()

### Community 42 - "Community 42"
Cohesion: 0.10
Nodes (22): compact_indexes(), git(), main(), module_indexes(), page_hashes(), python_import_leads(), source_leads(), write_json() (+14 more)

### Community 43 - "Community 43"
Cohesion: 0.10
Nodes (28): AnimalForm(), defaults, BiforReview(), confirm(), editPhotos(), resetCheck(), CameraCapture(), close() (+20 more)

### Community 44 - "Community 44"
Cohesion: 0.06
Nodes (35): env, runs-on, steps, timeout-minutes, CHECKPOINT_SHA, MKL_NUM_THREADS, OMP_NUM_THREADS, OPENBLAS_NUM_THREADS (+27 more)

### Community 45 - "Community 45"
Cohesion: 0.06
Nodes (35): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, GEMINI_API_KEY (+27 more)

### Community 49 - "Community 49"
Cohesion: 0.14
Nodes (17): export(), admit(), choose_batch(), file_hash(), manifest(), Memory, memory_sample(), MemoryUnavailable (+9 more)

### Community 50 - "Community 50"
Cohesion: 0.15
Nodes (30): empty_leave(), get_leave(), leave_breaks(), leave_by_date(), LeaveInput, normalize(), overlaps(), write() (+22 more)

### Community 51 - "Community 51"
Cohesion: 0.09
Nodes (27): PageContext, readChatPageContext(), agentRequest(), AnimalAction, managerQuestions, newId(), origins, ScheduleCard() (+19 more)

### Community 52 - "Community 52"
Cohesion: 0.09
Nodes (3): collect(), guide(), WorkflowDialogueTests

### Community 53 - "Community 53"
Cohesion: 0.07
Nodes (6): new_local_photo_writes(), track(), write(), mount_recovery_routes(), submit_amendment(), report()

### Community 54 - "Community 54"
Cohesion: 0.08
Nodes (14): validate(), add(), rule_finding(), expansion_candidates(), analyze(), analyze_input(), Observation, PhotoAnalysisInput (+6 more)

### Community 55 - "Community 55"
Cohesion: 0.12
Nodes (25): fact(), field_snapshot(), acknowledge_amendment_notice(), amendment_notices(), add(), _date_plan(), _field_effect(), _field_plan() (+17 more)

### Community 56 - "Community 56"
Cohesion: 0.07
Nodes (30): runs-on, steps, run, defaults, runs-on, steps, jobs, backend (+22 more)

### Community 57 - "Community 57"
Cohesion: 0.15
Nodes (12): AttemptLedger, BudgetDenied, load_allocation(), unsigned(), verify_append_only(), authorized(), committed_ledger(), main() (+4 more)

### Community 59 - "Community 59"
Cohesion: 0.13
Nodes (19): build_preview(), protection(), withdrawal_replay(), record_dependency(), build_withdrawal_plan(), child_decisions(), completed_replay(), dependencies() (+11 more)

### Community 60 - "Community 60"
Cohesion: 0.07
Nodes (28): runs-on, steps, timeout-minutes, jobs, acceptance, name, on, pull_request (+20 more)

### Community 61 - "Community 61"
Cohesion: 0.18
Nodes (9): events(), insert(), ReportHistoryTests, fails(), replay(), signature(), setup(), submit() (+1 more)

### Community 62 - "Community 62"
Cohesion: 0.12
Nodes (24): apply(), acknowledge(), active_report(), apply_replay(), apply_withdrawal_replay(), check_approval(), decide(), dump() (+16 more)

### Community 63 - "Community 63"
Cohesion: 0.13
Nodes (18): bind(), plan(), capture_effects(), downstream(), fact_review_preview(), replay_plan(), _active_sources(), evaluate() (+10 more)

### Community 64 - "Community 64"
Cohesion: 0.11
Nodes (19): allowed(), next_task(), report_date_rule(), result_code(), workflow_graph(), edge(), node(), care_guide() (+11 more)

### Community 65 - "Community 65"
Cohesion: 0.16
Nodes (18): backlog_snapshot(), candidate_conflicts(), current_conflicts(), local_schedule_enabled(), validate_candidate_changes(), earliest_allows(), applied_baseline_digest(), apply() (+10 more)

### Community 66 - "Community 66"
Cohesion: 0.12
Nodes (6): Fixture, HTTPTests, connect(), get(), crop(), TestInference

### Community 67 - "Community 67"
Cohesion: 0.26
Nodes (19): amend(), bind_origins(), digest(), dump(), exists(), get_row(), key_of(), _last_observation() (+11 more)

### Community 68 - "Community 68"
Cohesion: 0.09
Nodes (12): duplicate_groups(), inbound_paths(), lifecycle_candidates(), lifecycle_changed_blob_layers(), at_root(), lifecycle_source_leads(), LifecycleFeatureCache, markdown_lifecycle_features() (+4 more)

### Community 69 - "Community 69"
Cohesion: 0.13
Nodes (9): is_path(), provision(), publish(), validate_db(), main(), apply(), download(), main() (+1 more)

### Community 70 - "Community 70"
Cohesion: 0.08
Nodes (23): jobs, seed, name, on, push, permissions, actions, contents (+15 more)

### Community 71 - "Community 71"
Cohesion: 0.08
Nodes (23): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, jobs, replay-fixed-history, name (+15 more)

### Community 72 - "Community 72"
Cohesion: 0.15
Nodes (14): api(), binding(), candidate_runs(), check_job_evidence(), check_runs(), collect(), collect_job_evidence(), inspect_owner_branch_protection() (+6 more)

### Community 73 - "Community 73"
Cohesion: 0.18
Nodes (10): acceptance_snapshot(), classifications(), clustered_interval(), compare(), reduction(), summarize(), timings(), validated_index() (+2 more)

### Community 74 - "Community 74"
Cohesion: 0.13
Nodes (4): RouteTests, V3HTTPTests, V4HTTPTests, VoidHTTPTests

### Community 75 - "Community 75"
Cohesion: 0.20
Nodes (16): report_draft(), cancel_session(), clinical_hash(), confirm(), dump(), live_status(), load(), now() (+8 more)

### Community 76 - "Community 76"
Cohesion: 0.16
Nodes (11): digest(), inventory(), main(), model_inventory(), candidate_age(), id_digest(), main(), reconcile() (+3 more)

### Community 77 - "Community 77"
Cohesion: 0.16
Nodes (16): evaluate_workflows(), mount(), cancel_reports(), extension_version(), checked_session_version(), evaluation(), message(), run_typed_read_plan() (+8 more)

### Community 78 - "Community 78"
Cohesion: 0.17
Nodes (15): describe_next(), outcomes(), workflow_lines(), knowledge_lookup(), care_task_steps(), guide(), health_flow(), own_tasks() (+7 more)

### Community 79 - "Community 79"
Cohesion: 0.19
Nodes (13): graph_impacts(), committed_index_current(), dirty_sources(), eligible(), git(), main(), manifest(), query() (+5 more)

### Community 80 - "Community 80"
Cohesion: 0.15
Nodes (8): migrate(), migrate(), from_surgery(), migrate(), SharedMigrationTests, ensure_shift_event_day(), ensure_task_event_id(), migrate_schema()

### Community 81 - "Community 81"
Cohesion: 0.17
Nodes (5): BudgetMiddleware, Admission, app(), receive(), send()

### Community 82 - "Community 82"
Cohesion: 0.18
Nodes (10): compatible(), pair_vector(), PetMatchModel, proxy_label(), questions(), read_json(), sha(), validate_answers() (+2 more)

### Community 83 - "Community 83"
Cohesion: 0.18
Nodes (14): _anchor_error(), _anchor_latest(), _hex_digest(), owner_anchor_revoke_signer(), owner_ledger_digest(), owner_recovery_inspection(), inspect_ledger(), open_snapshot() (+6 more)

### Community 84 - "Community 84"
Cohesion: 0.15
Nodes (15): active_state(), append_only_errors(), audit(), blob(), changes(), check_append_history(), check_reference(), digest() (+7 more)

### Community 85 - "Community 85"
Cohesion: 0.15
Nodes (4): local_unresolved_tasks(), task_event_scope(), LocalQualityTests, TaskEventScopeTests

### Community 88 - "Community 88"
Cohesion: 0.27
Nodes (9): vector(), classify(), cosine(), dog_ocean(), human_ocean(), human_scores(), validate_profile(), validate_questionnaire() (+1 more)

### Community 89 - "Community 89"
Cohesion: 0.17
Nodes (13): consume_owner_shadow_challenge(), operation(), issue_owner_shadow_challenge(), operation(), _owner_attestation_errors(), owner_bootstrap_errors(), owner_bootstrap_message(), owner_payload_errors() (+5 more)

### Community 91 - "Community 91"
Cohesion: 0.12
Nodes (4): ask(), preview(), now(), preview()

### Community 94 - "Community 94"
Cohesion: 0.19
Nodes (10): adjacentQuarterHourPairs(), DailyTimeline(), fmt(), minutes(), priorityColor(), Props, TimelineTask, TimeColumn (+2 more)

### Community 95 - "Community 95"
Cohesion: 0.13
Nodes (14): compilerOptions, allowImportingTsExtensions, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+6 more)

### Community 98 - "Community 98"
Cohesion: 0.27
Nodes (10): _availability(), _current(), _exists(), expand(), _instance(), _manual_or_report(), _order(), register() (+2 more)

### Community 99 - "Community 99"
Cohesion: 0.19
Nodes (7): decision_endpoint(), decorate(), call(), decision_trace(), measured(), call(), receipt_ref()

### Community 101 - "Community 101"
Cohesion: 0.22
Nodes (6): DogModel, read_json(), sha256(), validate_preprocessing(), ModelContractTests, NativeSmokeTests

### Community 102 - "Community 102"
Cohesion: 0.15
Nodes (13): runs-on, timeout-minutes, runs-on, timeout-minutes, jobs, adoption-speed-browser, adoption-speed-integration, petmatch (+5 more)

### Community 103 - "Community 103"
Cohesion: 0.32
Nodes (3): rank_candidates(), animal(), PriorityPolicyTests

### Community 104 - "Community 104"
Cohesion: 0.17
Nodes (11): concurrency, cancel-in-progress, group, name, on, pull_request, workflow_dispatch, permissions (+3 more)

### Community 105 - "Community 105"
Cohesion: 0.18
Nodes (12): env, env, GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, SHELTER_AUTH_PASSWORDS (+4 more)

### Community 106 - "Community 106"
Cohesion: 0.29
Nodes (12): steps, steps, AGENT_BACKEND_DIR, steps, steps, env, if, name (+4 more)

### Community 107 - "Community 107"
Cohesion: 0.17
Nodes (12): GEMINI_API_KEY, GOOGLE_API_KEY, LLM_ENABLED, SHELTER_AUTH_PASSWORDS, SHELTER_MODEL_MODE, SHELTER_PHOTO_BUCKET, SHELTER_REQUIRE_OBJECT_STORAGE, VITE_API_URL (+4 more)

### Community 111 - "Community 111"
Cohesion: 0.33
Nodes (4): item_column(), item_value(), score_row(), FeatureTests

### Community 112 - "Community 112"
Cohesion: 0.25
Nodes (4): contextualize(), page_task(), answer(), dispatch()

### Community 114 - "Community 114"
Cohesion: 0.18
Nodes (11): with, cache, cache-dependency-path, if-no-files-found, name, node-version, path, persist-credentials (+3 more)

### Community 115 - "Community 115"
Cohesion: 0.18
Nodes (11): repetitions, run_real_gemini, workflow_dispatch, default, description, options, type, default (+3 more)

### Community 116 - "Community 116"
Cohesion: 0.18
Nodes (11): with, cache, cache-dependency-path, fetch-depth, if-no-files-found, name, node-version, path (+3 more)

### Community 117 - "Community 117"
Cohesion: 0.18
Nodes (10): if, needs, runs-on, timeout-minutes, jobs, frontend-build, name, permissions (+2 more)

### Community 118 - "Community 118"
Cohesion: 0.18
Nodes (11): tested_sha, on, pull_request, push, workflow_dispatch, branches, branches, default (+3 more)

### Community 119 - "Community 119"
Cohesion: 0.18
Nodes (11): with, cache, cache-dependency-path, fetch-depth, if-no-files-found, name, node-version, path (+3 more)

### Community 123 - "Community 123"
Cohesion: 0.20
Nodes (9): name, on, pull_request, push, permissions, contents, branches, branches (+1 more)

### Community 124 - "Community 124"
Cohesion: 0.20
Nodes (10): runs-on, run, defaults, runs-on, runs-on, jobs, backend, frontend (+2 more)

### Community 125 - "Community 125"
Cohesion: 0.33
Nodes (10): steps, steps, steps, steps, continue-on-error, if, name, run (+2 more)

### Community 126 - "Community 126"
Cohesion: 0.20
Nodes (9): runs-on, runs-on, timeout-minutes, jobs, budget-contract, dry-run, name, permissions (+1 more)

### Community 127 - "Community 127"
Cohesion: 0.20
Nodes (10): with, if-no-files-found, merge-multiple, name, node-version, path, pattern, persist-credentials (+2 more)

### Community 128 - "Community 128"
Cohesion: 0.20
Nodes (10): with, if-no-files-found, merge-multiple, name, path, pattern, persist-credentials, python-version (+2 more)

### Community 129 - "Community 129"
Cohesion: 0.27
Nodes (7): apply_lifecycle_link_repair(), _batch_fsync_dir(), _batch_load(), _batch_lock(), _batch_private(), _batch_store(), recover_lifecycle_link_batch()

### Community 132 - "Community 132"
Cohesion: 0.42
Nodes (6): day_range(), execute(), hours(), overlap(), period_bounds(), staff_metrics()

### Community 133 - "Community 133"
Cohesion: 0.31
Nodes (4): classify(), diagnose(), inventory(), timestamp()

### Community 134 - "Community 134"
Cohesion: 0.36
Nodes (7): AnimalList(), setHealth(), setQ(), setSpecies(), setStay(), setTask(), update()

### Community 135 - "Community 135"
Cohesion: 0.36
Nodes (9): steps, steps, steps, if, name, run, shell, uses (+1 more)

### Community 136 - "Community 136"
Cohesion: 0.25
Nodes (9): strategy, runs-on, strategy, timeout-minutes, fixed-baselines, commit, rows, fail-fast (+1 more)

### Community 137 - "Community 137"
Cohesion: 0.22
Nodes (5): _anchor_separate(), init_owner_rollback_anchor(), owner_anchored_scope_receipt_status(), owner_scope_receipt_status(), _owner_store_path()

### Community 138 - "Community 138"
Cohesion: 0.22
Nodes (3): DiagnosticTest, expected(), check()

### Community 141 - "Community 141"
Cohesion: 0.22
Nodes (8): buildCommand, main, git, deploymentEnabled, installCommand, outputDirectory, rewrites, $schema

### Community 142 - "Community 142"
Cohesion: 0.39
Nodes (4): advance_turn(), draft_decision(), Phase, transition()

### Community 143 - "Community 143"
Cohesion: 0.29
Nodes (3): duration_estimate(), replay(), run_workload()

### Community 144 - "Community 144"
Cohesion: 0.25
Nodes (7): jobs, pilot, name, permissions, contents, runs-on, timeout-minutes

### Community 145 - "Community 145"
Cohesion: 0.25
Nodes (8): CHATBOT_PILOT_REPORT, GEMINI_API_KEY, GOOGLE_API_KEY, LLM_DATA_APPROVED, LLM_ENABLED, LLM_MAX_REQUESTS_PER_DAY, LLM_MAX_REQUESTS_PER_MINUTE, env

### Community 146 - "Community 146"
Cohesion: 0.43
Nodes (8): steps, steps, steps, if, name, run, uses, working-directory

### Community 147 - "Community 147"
Cohesion: 0.25
Nodes (8): plan, base, gate_changed, head, runtime_changed, outputs, runs-on, timeout-minutes

### Community 151 - "Community 151"
Cohesion: 0.29
Nodes (7): cancel-in-progress, group, real-gemini, concurrency, if, runs-on, timeout-minutes

### Community 152 - "Community 152"
Cohesion: 0.29
Nodes (7): on, pull_request, push, workflow_dispatch, branches, branches, paths-ignore

### Community 153 - "Community 153"
Cohesion: 0.29
Nodes (7): mock-workflow, mode, runs-on, strategy, timeout-minutes, fail-fast, matrix

### Community 154 - "Community 154"
Cohesion: 0.29
Nodes (7): on, pull_request, push, workflow_dispatch, branches, branches, paths-ignore

### Community 155 - "Community 155"
Cohesion: 0.43
Nodes (7): steps, steps, steps, id, name, run, uses

### Community 158 - "Community 158"
Cohesion: 0.38
Nodes (3): AmendmentContract, build_test(), test()

### Community 159 - "Community 159"
Cohesion: 0.33
Nodes (3): apply(), die_after(), recover()

### Community 160 - "Community 160"
Cohesion: 0.33
Nodes (4): _active(), record_submission(), record_withdrawal(), bind()

### Community 165 - "Community 165"
Cohesion: 0.40
Nodes (5): BEFORE, GH_TOKEN, HEAD, TESTED_SHA, env

### Community 166 - "Community 166"
Cohesion: 0.40
Nodes (5): if, needs, runs-on, timeout-minutes, evidence

### Community 167 - "Community 167"
Cohesion: 0.40
Nodes (3): lifecycle_git_scope(), at_root(), name_status_records()

### Community 173 - "Community 173"
Cohesion: 0.70
Nodes (4): fault(), files(), fk_connection(), snapshot()

### Community 174 - "Community 174"
Cohesion: 0.50
Nodes (4): AGENT_BACKEND_DIR, CHATBOT_TEST_GEMINI_API_KEY, RESEARCH_REPETITIONS, env

### Community 175 - "Community 175"
Cohesion: 0.50
Nodes (4): needs, runs-on, timeout-minutes, historical-analysis

### Community 176 - "Community 176"
Cohesion: 0.50
Nodes (4): paired-analysis, needs, runs-on, timeout-minutes

### Community 183 - "Community 183"
Cohesion: 0.83
Nodes (3): fault(), files(), snapshot()

## Knowledge Gaps
- **62 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `WeeklyTests` connect `Community 41` to `Community 0`, `Community 192`, `Community 163`, `Community 8`, `Community 171`, `Community 140`, `Community 173`, `Community 110`, `Community 47`, `Community 143`, `Community 17`, `Community 172`, `Community 19`, `Community 54`, `Community 183`, `Community 184`, `Community 185`, `Community 91`?**
  _High betweenness centrality (0.073) - this node is a cross-community bridge._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.03934571175950486 - nodes in this community are weakly interconnected._
- **Why does `DraftTests` connect `Community 58` to `Community 0`, `Community 96`, `Community 34`, `Community 33`, `Community 46`, `Community 48`, `Community 52`, `Community 121`, `Community 187`, `Community 188`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.054164239953407106 - nodes in this community are weakly interconnected._
- **Why does `mount()` connect `Community 32` to `Community 1`, `Community 65`, `Community 99`, `Community 77`, `Community 14`, `Community 80`, `Community 113`, `Community 50`, `Community 53`, `Community 54`, `Community 85`, `Community 22`, `Community 31`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Should `Community 2` be split into smaller, more focused modules?**
  _Cohesion score 0.05964912280701754 - nodes in this community are weakly interconnected._
- **Should `Community 3` be split into smaller, more focused modules?**
  _Cohesion score 0.048618048618048616 - nodes in this community are weakly interconnected._