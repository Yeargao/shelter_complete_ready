# Retired prediction model historical reference

Owner's 2026-12-01 complete-removal instruction explicitly supersedes the earlier retention policy for confirmed retired-only assets. Original fixed reference: [3fb1519770a7bb65a49e4bdc3d02111bc28dc4ea](https://github.com/Yeargao/shelter_complete_ready/tree/3fb1519770a7bb65a49e4bdc3d02111bc28dc4ea). Git history remains intact. Current core care/AI/OR-Tools functionality and immutable datasets remain protected. No production data accessed.

Evidence: prior README states the Stage2/occupancy adapters and model directories are offline only. `backend/main.py` retains authenticated fail-closed retired endpoints, tested by `tests/test_cold_start.py`. Graphify Stage2 leads were occupancy, historical model integration/resource tests and mixed `test_local_minimal_update.py`; direct source confirms its three care tests do not require the historical model fixture. N3 current replay was the remaining explicit model CI consumer; it is replaced by pinned historical reproduction below, while the original fixed N3 visual baseline retains the historical environment solely for its original visual contract. The current isolated browser no longer installs CatBoost. The frozen historical N2 visual job is unchanged. No current Python production requirement or npm dependency changed in this increment.

Historical replay in a separate trusted worktree (never set a production DB path):

```bash
git worktree add --detach ../shelter-legacy-models 3fb1519770a7bb65a49e4bdc3d02111bc28dc4ea
cd ../shelter-legacy-models
python -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.txt 'catboost>=1.2.8,<2' 'lightgbm>=4.0,<5'
.venv/bin/python -m unittest discover -s tests -p test_stage2_integration.py -v
.venv/bin/python -m unittest discover -s tests -p test_resource_coverage.py -v
```

Historical tests: TestStage2Integration (3 cases), TestResourceCoverage (2 cases), and `LocalUpdateTests.test_stage2_metrics_still_use_saved_files` (1 historical assertion group; the same metrics contract remains in the historical integration test). Current three mixed-file care tests remain. Historical tests were not run during this change; they are not current acceptance evidence.

## Deletion inventory

All rows DELETE / HISTORICAL_REFERENCE; direct dependencies are the retired LightGBM/CatBoost training and prediction adapters, outputs, tests and historical replay. Old blob links are fixed at the reference SHA. Gross tracked bytes: 12264746. Net size and CI measured after candidate; generated Graphify not yet rebuilt. Existing current-model CLIP/Gemini settings, shared libraries, frozen corpora, official DB and migration remain.

| Path | Bytes | Old blob | Original role |
|---|---:|---|---|
| `backend/occupancy_dashboard.py` | 4528 | `6fcbe1b951a3778e35bc1a32569b7ef529e1a783` | retired offline inference adapter |
| `backend/stage2_service.py` | 25721 | `c80c7389ab315a349454c95f4b1ec002b6f994e4` | retired offline inference adapter |
| `models/intakes_catboost.cbm` | 2496584 | `0afdfa0169285172250e2bdd1af7a8f30739506f` | retired CatBoost model |
| `models/outcomes_catboost.cbm` | 3309568 | `a665b503c283108490e786c95094217fd6cce7ba` | retired CatBoost model |
| `stage2_training/README.md` | 3812 | `7bfe0c964e99b8679005ce7b82f0573c4a3e1340` | historical training code/config/documentation |
| `stage2_training/README_差異安裝說明.md` | 5146 | `f0f34a2022651c594b19221bd127cec3f60cdaba` | historical training code/config/documentation |
| `stage2_training/catboost/train.py` | 3642 | `f62b04b6d274e055bf7d8127062a5a962803bf09` | historical training code/config/documentation |
| `stage2_training/common/__init__.py` | 0 | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` | historical training code/config/documentation |
| `stage2_training/common/metrics.py` | 2101 | `2d71a4da023d318a08248c1cb9830366b0059364` | historical training code/config/documentation |
| `stage2_training/inputs/catboost_daily.csv` | 678871 | `bcb3533aa4a8f409ba1b69ac89610c53f3f85e07` | historical training input |
| `stage2_training/inputs/data_report.json` | 1428 | `6642b7b098fae277507040be30f030ea40f54228` | historical training input |
| `stage2_training/inputs/lightgbm_hazard.csv` | 3484229 | `fd64d55535a5e9971dd78b9590aa7c123bbe81ba` | historical training input |
| `stage2_training/inputs/resource_by_condition.csv` | 99936 | `49650abeebc51982ead50a3ce9f83376c1022089` | historical training input |
| `stage2_training/lightgbm_hazard/evaluate.py` | 4313 | `bf44958748cffc03dcdc4490f16e1d854675fc58` | historical training code/config/documentation |
| `stage2_training/lightgbm_hazard/train.py` | 6935 | `6fb957f9b49c3551140db3d54cdbc3ec785bbb77` | historical training code/config/documentation |
| `stage2_training/outputs/catboost/exit_count/best_model.cbm` | 295148 | `8722a52eb92e4ee7d775eceb42354e29537df99c` | historical trained model/evaluation output |
| `stage2_training/outputs/catboost/exit_count/feature_importance.csv` | 458 | `ae8b30dabf5cf50e0037d04e4c688795a394de02` | historical trained model/evaluation output |
| `stage2_training/outputs/catboost/exit_count/metrics.json` | 391 | `0221d023060b24cd69f0dad3eda7fbb1daebe1d4` | historical trained model/evaluation output |
| `stage2_training/outputs/catboost/exit_count/metrics_by_species.csv` | 432 | `0ab41cf91d569ba1b0885586ab0decd008d0e4f2` | historical trained model/evaluation output |
| `stage2_training/outputs/catboost/exit_count/optuna.db` | 151552 | `8b9eb6da077441bdf7dd55c30ff43ec83502c548` | historical trained model/evaluation output |
| `stage2_training/outputs/catboost/exit_count/optuna_trials.csv` | 12331 | `7de96f1763f83302d1c677c364177577f87fb472` | historical trained model/evaluation output |
| `stage2_training/outputs/catboost/exit_count/test_predictions.csv` | 15108 | `b7cb6bf7eb5d8f26d78aef048ee4addd8aba8bcd` | historical trained model/evaluation output |
| `stage2_training/outputs/catboost/intake_count/best_model.cbm` | 177388 | `edde27968c1a34aaacaafc9cf7b699c0053ab536` | historical trained model/evaluation output |
| `stage2_training/outputs/catboost/intake_count/feature_importance.csv` | 461 | `66a7bb09a2638b32fc141d40f20c070f19e25f6e` | historical trained model/evaluation output |
| `stage2_training/outputs/catboost/intake_count/metrics.json` | 387 | `a2678ebf28b9394387137b9f2b35af8bf6a1c2a8` | historical trained model/evaluation output |
| `stage2_training/outputs/catboost/intake_count/metrics_by_species.csv` | 429 | `2d63f34f0020122e992a870e8fd4d0c9a0f141d4` | historical trained model/evaluation output |
| `stage2_training/outputs/catboost/intake_count/optuna.db` | 151552 | `d159a9b3aa8c8ffe518568474db6d0309402e591` | historical trained model/evaluation output |
| `stage2_training/outputs/catboost/intake_count/optuna_trials.csv` | 12343 | `deedfdab0836ce9d0ce966a6ff8f117810a94504` | historical trained model/evaluation output |
| `stage2_training/outputs/catboost/intake_count/test_predictions.csv` | 15168 | `4f050d35cfe699dc36f92d5e8d600f73e11913b1` | historical trained model/evaluation output |
| `stage2_training/outputs/catboost/run_summary.json` | 993 | `d5d2ee283bd04e5c6fa319a2f762ecea97ed696f` | historical trained model/evaluation output |
| `stage2_training/outputs/lightgbm_hazard/best_models.pkl` | 1029185 | `4b5cf019b26f334765bac992c503835254c3b946` | historical trained model/evaluation output |
| `stage2_training/outputs/lightgbm_hazard/calibration.csv` | 7706 | `a309901722cf1d0d78776e0cd87448599a7ea679` | historical trained model/evaluation output |
| `stage2_training/outputs/lightgbm_hazard/calibration_20261116_200706.csv` | 7692 | `48d31a4cf79f616f494fe7b5a9c244895d3f73fb` | historical trained model/evaluation output |
| `stage2_training/outputs/lightgbm_hazard/evaluation_summary_20261116_200706.json` | 756 | `ef09bbf8a2d1a9946f8fce858b8f733176805381` | historical trained model/evaluation output |
| `stage2_training/outputs/lightgbm_hazard/metrics_by_cause.csv` | 849 | `10e9fbfd1214cc0adaaad02a1580798483387962` | historical trained model/evaluation output |
| `stage2_training/outputs/lightgbm_hazard/metrics_by_cause_backup.csv` | 855 | `bc88d69e374a8a7ac17a7327c7d3e7909c5c27e3` | historical trained model/evaluation output |
| `stage2_training/outputs/lightgbm_hazard/optuna.db` | 221184 | `10a3ba7a8eac8698d3981ad254e80b519e8bcdf0` | historical trained model/evaluation output |
| `stage2_training/outputs/lightgbm_hazard/optuna_trials.csv` | 29870 | `36097ef0eff48504e464572d4c7890b4f5f8e497` | historical trained model/evaluation output |
| `stage2_training/outputs/lightgbm_hazard/run_summary.json` | 695 | `f534fca7c0dfcaad32ae97a56d730a758f34777d` | historical trained model/evaluation output |
| `stage2_training/requirements.txt` | 82 | `f467cb37840af5c9ab44871655e3e17b4558d9c5` | historical training code/config/documentation |
| `tests/test_resource_coverage.py` | 2356 | `1fc388d09916e3b52c9c80df214216ff6db75982` | historical prediction regression |
| `tests/test_stage2_integration.py` | 2561 | `c15d699c5a1c24d7d5d83746d077ab783dc47e68` | historical prediction regression |

## Pending / retained

- Current safety and care tests, explicit 410 and role checks; verify exact candidate CI and graph before marking complete.
- External cached API/CLI callers cannot be fully identified from GitHub static search. Minimal compatibility boundaries remain pending separate evidence; no old prediction implementation remains in this candidate.
- `backend/enrich_animal_needs.py`, `animal_needs_preview.csv`, `smart_monitor.py`, demo reset helpers and old withdrawal internals need separate dependency/safety review; not deleted here. `austin_intakes...csv`, `daily_history.csv`, seed/backup SQLite and current research are not authorized for blind deletion.
- Local DNS blocks clone and local Graphify/CI; code search returned false negatives, so direct source/Graphify and CI are required. No final research or production acceptance claim.


## 2026-12-01 — PR #14 additional retired demo assets

Additional DELETE inventory (historical SHA unchanged: `3fb1519770a7bb65a49e4bdc3d02111bc28dc4ea`). Graphify module pages identify only the reset-specific test as a caller of reset_showcase_tasks and no static callers of enrich or reset_demo_animals; original scripts, selected runtime/tests, all 13 workflows and relevant tooling were directly inspected. Current CI adds a tracked-code reference scan and no-write HTTP checks. Exact-head tests pending.

| Path | Bytes | Original blob | Reason |
|---|---:|---|---|
| `backend/animal_needs_preview.csv` | 12937 | `3d6a8648eb7717223097cb3117cf5d79d69c231c` | Generated rule-based demo estimate; sole producer is enrich_animal_needs.py, no operational consumer in scoped source review. |
| `backend/enrich_animal_needs.py` | 3970 | `22b67db903b692574e3bc09d529a31664ae885bc` | Archived 162-animal offline rule-estimate writer; current database resource coefficients remain in the live application. |
| `backend/tools/demo_animals_baseline_manifest.json` | 22202 | `8b575653c078b54396d46574f869c7a92aacefc5` | Demo reset fingerprint manifest referenced by retired reset_demo_animals_80_82.py; historical original blob remains accessible. |
| `backend/tools/reset_demo_animals_80_82.py` | 16021 | `2a65e240ab3c9cc0d05a9ebc7a3966e8aa222044` | Standalone demo reset scopes A/B/C retired; no static cross-module caller or current workflow invocation in scoped review. |
| `backend/tools/reset_showcase_tasks.py` | 5681 | `f4fc0dc9f7d6046da1a44240b855bf907f907ed4` | Standalone destructive global demo task reset; Graphify direct caller is dedicated historical test. |
| `tests/test_task_demo_reset.py` | 2402 | `ed5e1ee40338343572df92627159e9119d2d2820` | One historical test solely exercises the removed reset CLI on a disposable copy. Preserve pinned replay, replace live safety coverage with no-write 401/403/410 assertions. |

Historical reset test: `python -m unittest discover -s tests -p test_task_demo_reset.py -v` in an isolated worktree at the pinned SHA; this test creates a temporary SQLite copy. Never run the old CLI against live data. Current replacement checks all five retired reset endpoints reject unauthenticated/unauthorized/manager execution without DB writes, and excludes these paths from OpenAPI. The existing `demo_ui_state` compatibility data path and original DB/backup/fixture are retained. Austin intake CSV also retained because import_austin_162.py references it. `smart_monitor.py` remains BLOCKED because the external scheduled command has not been verified; old withdrawal internals remain BLOCKED pending shared dependency audit. Historical reset replay not executed in this turn.
