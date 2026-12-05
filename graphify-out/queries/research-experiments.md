# research-experiments

Source SHA: `4acb6ba6a053b4e229d5da1b9b7bdcd645f9b697`

Matched 56 nodes; showing 35 nodes and up to 40 adjacent edges.
Static extraction only; verify all edges against source.

## Nodes
- analyze_chatbot_experiment.py — `tests/analyze_chatbot_experiment.py:L1`
- benchmark_reversal_preview.py — `tests/benchmark_reversal_preview.py:L1`
- hybrid_corpus.py — `tests/hybrid_corpus.py:L1`
- run_hybrid_scenarios.py — `tests/run_hybrid_scenarios.py:L1`
- run_real_chatbot_experiment.py — `tests/run_real_chatbot_experiment.py:L1`
- acceptance_snapshot() — `tests/analyze_chatbot_experiment.py:L150`
- classifications() — `tests/analyze_chatbot_experiment.py:L11`
- clustered_interval() — `tests/analyze_chatbot_experiment.py:L184`
- compact_report() — `tests/analyze_chatbot_experiment.py:L171`
- compare() — `tests/analyze_chatbot_experiment.py:L202`
- Compute reproducible secondary metrics from paired scenario reports. — `tests/analyze_chatbot_experiment.py:L1`
- No savings when the denominator or either measurement is unknown. — `tests/analyze_chatbot_experiment.py:L134`
- Exploratory paired bootstrap. Sample whole families with replacement. — `tests/analyze_chatbot_experiment.py:L185`
- reduction() — `tests/analyze_chatbot_experiment.py:L133`
- summarize() — `tests/analyze_chatbot_experiment.py:L46`
- timings() — `tests/analyze_chatbot_experiment.py:L38`
- validated_index() — `tests/analyze_chatbot_experiment.py:L140`
- fingerprint_database() — `tests/benchmark_reversal_preview.py:L48`
- graph_fixture() — `tests/benchmark_reversal_preview.py:L7`
- main() — `tests/benchmark_reversal_preview.py:L55`
- Measure the existing real SQLite dry-run preview without mutating live records. — `tests/benchmark_reversal_preview.py:L1`
- Add actual task and report edges, all scoped to the benchmark animal. — `tests/benchmark_reversal_preview.py:L8`
- allocate() — `tests/hybrid_corpus.py:L23`
- build() — `tests/hybrid_corpus.py:L115`
- describe() — `tests/hybrid_corpus.py:L45`
- family() — `tests/hybrid_corpus.py:L18`
- Author and validate the frozen workflow-instance corpus. — `tests/hybrid_corpus.py:L1`
- Minimize changes to the original assignments while keeping whole families. — `tests/hybrid_corpus.py:L24`
- validate() — `tests/hybrid_corpus.py:L129`
- main() — `tests/run_hybrid_scenarios.py:L365`
- missing_capabilities() — `tests/run_hybrid_scenarios.py:L355`
- Execute frozen workflow scenarios through real authenticated HTTP routes. Each… — `tests/run_hybrid_scenarios.py:L1`
- Synthetic-only: retain original final-state assertions and add RBAC, evidence… — `tests/run_hybrid_scenarios.py:L165`
- run_case() — `tests/run_hybrid_scenarios.py:L306`
- Scenario — `tests/run_hybrid_scenarios.py:L35`

## Edges
- analyze_chatbot_experiment.py → acceptance_snapshot() (contains; EXTRACTED)
- analyze_chatbot_experiment.py → classifications() (contains; EXTRACTED)
- analyze_chatbot_experiment.py → clustered_interval() (contains; EXTRACTED)
- analyze_chatbot_experiment.py → compact_report() (contains; EXTRACTED)
- analyze_chatbot_experiment.py → compare() (contains; EXTRACTED)
- analyze_chatbot_experiment.py → reduction() (contains; EXTRACTED)
- analyze_chatbot_experiment.py → summarize() (contains; EXTRACTED)
- analyze_chatbot_experiment.py → timings() (contains; EXTRACTED)
- analyze_chatbot_experiment.py → validated_index() (contains; EXTRACTED)
- compare() → acceptance_snapshot() (calls; EXTRACTED)
- compare() → clustered_interval() (calls; EXTRACTED)
- compare() → reduction() (calls; EXTRACTED)
- compare() → summarize() (calls; EXTRACTED)
- compare() → validated_index() (calls; EXTRACTED)
- Compute reproducible secondary metrics from paired scenario reports. → analyze_chatbot_experiment.py (rationale_for; EXTRACTED)
- No savings when the denominator or either measurement is unknown. → reduction() (rationale_for; EXTRACTED)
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
