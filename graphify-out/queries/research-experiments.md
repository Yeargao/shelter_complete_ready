# research-experiments

Source SHA: `b57ab9ba59e53321000938a91cb71c106d50c33b`

Matched 49 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- analyze_chatbot_experiment.py — `tests/analyze_chatbot_experiment.py:L1`
- benchmark_reversal_preview.py — `tests/benchmark_reversal_preview.py:L1`
- hybrid_corpus.py — `tests/hybrid_corpus.py:L1`
- run_hybrid_scenarios.py — `tests/run_hybrid_scenarios.py:L1`
- run_real_chatbot_experiment.py — `tests/run_real_chatbot_experiment.py:L1`
- classifications() — `tests/analyze_chatbot_experiment.py:L11`
- clustered_interval() — `tests/analyze_chatbot_experiment.py:L99`
- compare() — `tests/analyze_chatbot_experiment.py:L117`
- Compute reproducible secondary metrics from paired scenario reports. — `tests/analyze_chatbot_experiment.py:L1`
- Exploratory paired bootstrap. Sample whole families with replacement. — `tests/analyze_chatbot_experiment.py:L100`
- summarize() — `tests/analyze_chatbot_experiment.py:L46`
- timings() — `tests/analyze_chatbot_experiment.py:L38`
- fingerprint_database() — `tests/benchmark_reversal_preview.py:L39`
- graph_fixture() — `tests/benchmark_reversal_preview.py:L7`
- main() — `tests/benchmark_reversal_preview.py:L46`
- Measure the existing real SQLite dry-run preview without mutating live records. — `tests/benchmark_reversal_preview.py:L1`
- Add actual task and report edges, all scoped to the benchmark animal. — `tests/benchmark_reversal_preview.py:L8`
- allocate() — `tests/hybrid_corpus.py:L23`
- build() — `tests/hybrid_corpus.py:L115`
- describe() — `tests/hybrid_corpus.py:L45`
- family() — `tests/hybrid_corpus.py:L18`
- Author and validate the frozen workflow-instance corpus. — `tests/hybrid_corpus.py:L1`
- Minimize changes to the original assignments while keeping whole families. — `tests/hybrid_corpus.py:L24`
- validate() — `tests/hybrid_corpus.py:L129`
- main() — `tests/run_hybrid_scenarios.py:L316`
- missing_capabilities() — `tests/run_hybrid_scenarios.py:L306`
- Execute frozen workflow scenarios through real authenticated HTTP routes. Each… — `tests/run_hybrid_scenarios.py:L1`
- run_case() — `tests/run_hybrid_scenarios.py:L258`
- Scenario — `tests/run_hybrid_scenarios.py:L32`
- .assert_final() — `tests/run_hybrid_scenarios.py:L60`
- .assert_initial() — `tests/run_hybrid_scenarios.py:L46`
- .assert_report() — `tests/run_hybrid_scenarios.py:L147`
- .chat() — `tests/run_hybrid_scenarios.py:L82`
- .command() — `tests/run_hybrid_scenarios.py:L130`
- .configure() — `tests/run_hybrid_scenarios.py:L79`

## Edges
- analyze_chatbot_experiment.py → classifications() (contains; EXTRACTED)
- analyze_chatbot_experiment.py → clustered_interval() (contains; EXTRACTED)
- analyze_chatbot_experiment.py → compare() (contains; EXTRACTED)
- analyze_chatbot_experiment.py → summarize() (contains; EXTRACTED)
- analyze_chatbot_experiment.py → timings() (contains; EXTRACTED)
- compare() → clustered_interval() (calls; EXTRACTED)
- compare() → summarize() (calls; EXTRACTED)
- Compute reproducible secondary metrics from paired scenario reports. → analyze_chatbot_experiment.py (rationale_for; EXTRACTED)
- Exploratory paired bootstrap. Sample whole families with replacement. → clustered_interval() (rationale_for; EXTRACTED)
- summarize() → classifications() (calls; EXTRACTED)
- summarize() → timings() (calls; EXTRACTED)
- benchmark_reversal_preview.py → fingerprint_database() (contains; EXTRACTED)
- benchmark_reversal_preview.py → graph_fixture() (contains; EXTRACTED)
- benchmark_reversal_preview.py → main() (contains; EXTRACTED)
- benchmark_reversal_preview.py → hybrid_corpus.py (imports_from; EXTRACTED)
- benchmark_reversal_preview.py → validate() (imports; EXTRACTED)
- benchmark_reversal_preview.py → run_hybrid_scenarios.py (imports_from; EXTRACTED)
- benchmark_reversal_preview.py → Scenario (imports; EXTRACTED)
- main() → fingerprint_database() (calls; EXTRACTED)
- main() → graph_fixture() (calls; EXTRACTED)
- main() → validate() (calls; EXTRACTED)
- main() → Scenario (calls; EXTRACTED)
- main() → .assert_final() (calls; INFERRED)
- main() → .assert_initial() (calls; INFERRED)
- Measure the existing real SQLite dry-run preview without mutating live records. → benchmark_reversal_preview.py (rationale_for; EXTRACTED)
- Add actual task and report edges, all scoped to the benchmark animal. → graph_fixture() (rationale_for; EXTRACTED)
- hybrid_corpus.py → allocate() (contains; EXTRACTED)
- hybrid_corpus.py → build() (contains; EXTRACTED)
- hybrid_corpus.py → describe() (contains; EXTRACTED)
- hybrid_corpus.py → family() (contains; EXTRACTED)
- hybrid_corpus.py → validate() (contains; EXTRACTED)
- allocate() → family() (calls; EXTRACTED)
- build() → allocate() (calls; EXTRACTED)
- build() → describe() (calls; EXTRACTED)
- build() → family() (calls; EXTRACTED)
- Author and validate the frozen workflow-instance corpus. → hybrid_corpus.py (rationale_for; EXTRACTED)
- Minimize changes to the original assignments while keeping whole families. → allocate() (rationale_for; EXTRACTED)
- validate() → build() (calls; EXTRACTED)
- validate() → family() (calls; EXTRACTED)
- run_hybrid_scenarios.py → hybrid_corpus.py (imports_from; EXTRACTED)
