# Model-only publication and isolated inference (2026-12-05)

Owner explicitly requested publishing the trained model to main without the original data. Scope: non-commercial academic research/showcase only, no raw listings, CSV, breed lookup table, historical demo profiles, database, labels or golden samples in the uploaded archive. Kaggle competition rules restrict redistribution of competition data; no unrestricted commercial-use license is inferred. The archive contains only native XGBoost UBJ weights, aggregate preprocessing/encoding parameters and model-only manifest, not per-listing rows. Archive `backend/adoption_assets/adoption_speed_model_only.zip` is 57,223 bytes; SHA-256 `d0ef93fc38ecef719fc5303ba53b752a5adae8d608ac4bdbe067e6e0e6dd3c49`; Git blob `470b3000181c55f7e8c0ae10cad3f3dd53249195`. Version petfinder-xgb-1500db1ccfa5, XGBoost 3.1.3. The model can be loaded independently using `AdoptionSpeedPredictor(archive, sha256)`; features are validated and no original data is needed. The actual archive is smoke-tested on independently specified synthetic probes; those predictions are software regression evidence, not empirical evaluation.

For the existing isolated research API, optionally point `ADOPTION_SPEED_MODEL_ARCHIVE` at the repository archive and `ADOPTION_SPEED_MODEL_ARCHIVE_SHA256` at its pinned hash above. Keep the separately authorized private `ADOPTION_MODEL_DIR` containing the original pinned `manifest.json`, `demo.json`, `golden.json` and the original isolated DB, with all existing environment gates. The model and encoder need not be duplicated in the private directory. The two manifests must match version and component digests. No automatic activation on a normal production DB, public user access, clinical eligibility inference or import. The original complete private bundle remains supported. Do not publish the historical data. The prior section is historical and its no-trained-weights statement predates this explicitly authorized model-only publication.

---

# Active adoption-speed integration (2026-12-05)

The owner supplied the original Kaggle training archive and lookup tables and requested integration and deployment. Private experiment selected XGBoost on 7,650 train/1,835 validation/1,986 test and 80 group-held-out historical display profiles. Native UBJ + JSON encoder exactly matched pipeline predictions for all 11,551 retained rows (max absolute error 0.0). No original/derived profile, breed table, trained weights or golden data is committed or published. Kaggle https://www.kaggle.com/competitions/petfinder-adoption-prediction/rules permits noncommercial research but restricts redistribution to nonparticipants; public operational deployment and derived-model rights remain unverified. The public repo contains generic code and independent test fixtures only.

Export and import on an authorized private machine using the supplied training experiment (train_adoption_speed.py, output/metrics.json, output/model.joblib):
```sh
python research/adoption/export_adoption_speed.py --experiment /private/adoption_speed_experiment --train /private/train.zip --breeds /private/BreedLabels.csv --colors /private/ColorLabels.csv --out /private/adoption-speed-bundle
python research/adoption/import_adoption_speed.py --manifest /private/adoption-speed-bundle/demo.json --db /private/adoption-speed-demo-80.sqlite3 --intake-reference 2026-12-05 --apply
python -m pip install -r backend/requirements.txt -r backend/requirements-adoption-speed.txt
```
Export requires original training versions (Python 3.13.5, sklearn 1.8.0, XGBoost 3.1.3), separate environment if needed. Set SHELTER_DB_PATH to the isolated DB **after** import, ADOPTION_EXPERIMENTAL_ENABLED=1, ADOPTION_MODEL_DIR to the private bundle, ADOPTION_SPEED_MANIFEST_SHA256 to independently verified manifest hash. Launch normal backend/frontend. Production DB paths fail closed; no runtime joblib. New route only accepts exact isolated data/manifest, keeps prior PetMatch replay only on its explicit isolated path. The feature projection checks exact source features, current animal row, source provenance, clinical unknown flags, and invalidates changed records. Display profiles model historical listing facts, not current clinical evidence. Serious-health profiles excluded, minor-health listing may participate only in simulated eligibility; no real-world approval. No fabricated vaccinations or deworming event history. Names/intake date simulated. Health status needs_review maps to historical minor only for exact matched demo record; no inference about current real animal. Stable descending model score after acceptance rules, with unknown/changed states reviewed. No automatic application or public user role expansion.

Local private isolated SQLite import: 80 rows (41 dogs, 39 cats), second import no-op, zero FK violations. Real model isolated router + fixture auth: 6 tests passed, 16 question combinations, all-no 25 / all-yes 58 with 22 review; not full main app/RBAC/browser or production proof. CI native fixture independent from original training; preserve old regression jobs. Browser previous failure was modal blocking nav; close modal using real button before checking same role/reflow assertions. Exact fc030108 native synthetic fixture CI passed; care collection failed missing SciPy. New candidate adds optional dependencies after cold-start and full enabled browser CI with actual manager/staff authentication and seven widths. Current exact-head CI, current main branch reconciliation and authorized deployment pending.

---

# Active candidate — adoption-speed priority (2026-12-05)

Owner changed direction: predict animal adoption speed from animal profile only; adopter questionnaire is a deterministic hard filter, not an ML input. Rank the harder-to-adopt eligible animals first. Prior PetMatch and synthetic return-risk work is historical; existing runtime and historical regression remain unchanged until validated replacement. No main merge or production change authorized.

## Source and model
Zadeh et al., Pet analytics: Predicting adoption speed of pets from their online profiles, Expert Systems with Applications 204 (2022), 117596, https://doi.org/10.1016/j.eswa.2022.117596 . Public abstract/section excerpts: PetFinder.my Kaggle profiles, 70/30 train/test, regression, tree, random forest, gradient boosting, neural network, text topic/SVD features; conclusion favors textual gradient boosting. Full paper and precise ASE target conversion unavailable. Do not claim exact replication.
Official data: https://www.kaggle.com/competitions/petfinder-adoption-prediction/data ; rules https://www.kaggle.com/competitions/petfinder-adoption-prediction/rules . Original access/terms and bytes unverified. Training label AdoptionSpeed: 0 same day, 1 1–7 days, 2 8–30 days, 3 31–90 days, 4 no adoption after 100 days (https://www.kaggle.com/c/petfinder-adoption-prediction/discussion/81597). Class 4 is not an exact duration. No fabricated outcome labels or reuse of return-risk labels. Train/test group by rescuer when feasible, exclude IDs/outcomes from features; retain 80 demo profiles outside all fitting. Candidate baseline: structured feature gradient boosting regression on ordinal 0–4, compare mean baseline, linear regression, decision tree, random forest and gradient boosting; report MSE/MAE, quadratic weighted kappa for rounded classes and slow-adoption ranking metrics. Optional text/SVD experiment after verified corpus/language and inference parity. Any differences from paper clearly documented. Model score is ordinal and not days or personalized adoption probability. Verify current profile feature mapping (species, age, breed, gender, care flags, health); missing features are not invented. No model training or artifact distribution before data authorization and provenance validation.

## Policy candidate
Server-only normalized current care facts plus staff-approved adoption eligibility and verified model score. Four initial yes/no questions (not dewormed, unvaccinated, unsterilized, injured). Strict schema, no implied answers; unresolved clinical facts, missing/invalid model scores or unknown eligibility go to review, not silently treated as safe. Inactive or explicitly ineligible excluded even if all answers yes; do not infer eligibility from active flag alone. Filter before ranking; descending ordinal score, stable ascending animal ID tie-break, no rounding before sort. Current questionnaire does not enter model. Policy implemented in backend/adoption_priority_policy.py, not mounted. Clinical state adapter, explicit eligibility authority, score caching/invalidation, actual model, UI/API, 80 records, RBAC and deployment pending. Keep manager-only route until separately authorized public-access design. No writes or answer persistence; no auto approval. Add seven-width UI and clinical regressions before cutover.

```sh
python -m unittest discover -s tests -p 'test_adoption_priority_policy.py' -v
```

Test fixture results are not empirical research or integration acceptance. Preserve historical records below.

---

# Active candidate — independently generated synthetic return-risk data (2026-12-05)

Owner approved self-generated synthetic data after confirming the Kaggle dataset is private. The private data is no longer a dependency. This is a wholly synthetic engineering simulation, not a reproduction of Dog Adoption Success or an empirical adoption-success model. No real animal/person records are used. `backend/adoption_return_risk_features.py` is the versioned feature contract (14 dog and 7 adopter attributes, categorical domains and numeric bounds). `synthetic_return_risk.py` generates 41,920 unique labeled events, each with a unique dog and adopter; separately generates 80 display dogs with independent seed namespace, no adopter or label. Age months, weight kg, stay days, daily alone hours and activity minutes; behavior scales 0–4 and flags 0/1. `returned=1` means simulated return, 0 simulated retention. Hypothetical nonlinear mismatch coefficients and random Gaussian/Bernoulli noise are fully visible in `simulated_logit`; neither coefficients nor prevalence are empirical, and not every feature affects the target. This is not a causal or safety model. Do not infer child/pet safety from behavior scores.

```sh
python -m pip install -r research/adoption/requirements-train.txt
python research/adoption/synthetic_return_risk.py --out artifacts/synthetic-data --seed 42
python research/adoption/train_synthetic_return_risk.py --data artifacts/synthetic-data --out artifacts/synthetic-model --seed 42
python -m unittest discover -s tests -p 'test_adoption_synthetic_return_risk.py' -v
```

Use fresh output directories. Fit preprocessing only on 29,344 train events; 6,288 validation for AP/Brier selection and F1 threshold; 6,288 locked test for selected model. Dummy, logistic regression, random forest and XGBoost compared. No calibration claim; probabilities refer to artificial distribution. Store metrics, exact split IDs, feature schema, hashes, trusted joblib bundle and golden cases. Joblib is training-only until runtime version and trusted artifact delivery are verified. No source-derived medical records; 80 dog CSV is reserved for later isolated transactional import. Existing PetMatch regression retained; runtime integration, SHAP, independent safety evaluation and deployment remain pending. CI results must be checked before claiming any pass. Historical source-audit notes below are not active requirements.

---

# Dog Adoption Success — migration candidate (2026-12-05)

Owner approved replacement of the active PetMatch implementation using synthetic adoption-event outcomes (`returned`: 0 kept, 1 returned). This is not a verified paper reproduction or real-world success probability. PetMatch remains the existing runtime until the replacement is verified; historical notes below are retained. No raw or derived data redistribution until publisher license review. Public references: https://www.kaggle.com/datasets/sergionefedov/dog-adoption-success-does-the-match-last ; https://www.kaggle.com/code/zohairbaloch/who-comes-back-predicting-dog-adoption-returns/log ; https://hyper.ai/en/datasets/54234 . Notebook reports 42,000 x 32; another notebook displays publisher dictionary names `age_years`, `weight_kg`, `days_in_shelter`, `previously_returned`. Original bytes not obtained.

Read-only source audit (not a training pipeline):

```sh
python research/adoption/return_risk_audit.py --csv path/to/events.csv --dictionary path/to/data_dictionary.csv --version VERIFIED_VERSION --license-reference VERIFIED_LICENSE_REFERENCE --out artifacts/return-risk/source-audit.json
python -m unittest discover -s tests -p 'test_adoption_return_risk_audit.py' -v
```

Supply actual source version/license reference, not placeholders. Audit reports hashes, dictionary agreement, row/column counts, binary labels, duplicates and blank counts; review dtype, nonblank unknown markers, units, category values and possible grouping keys independently. No automatic approval, model, 80-dog import or runtime changes. Do not publish audit output until license review. Reserve 80 complete dog rows before train/validation/test; exclude outcome-derived and post-adoption features. Compare Dummy, Logistic Regression, Random Forest and XGBoost after schema verification. See current CHECKPOINT/BLOCKERS.

---

# Active research: PetMatch-inspired alternative (2026-12-05)

Supersedes ManyDogs for active adoption API and workflow; old code and historical tests are retained. This is not an exact reproduction.
Sources: https://dspace.ups.edu.ec/handle/123456789/29961 (PDF pp.31–32: age, size, gender, good_with_children, good_with_dogs, good_with_cats); https://github.com/the-pudding/data/tree/06700edc46aa423f2c1247cddbad0aa1afd301e8/dog-shelters . The Pudding, Amber Thomas, PetFinder snapshot 2019-09-20; documentation reports 58,180 rows. CSV pinned to Git blob 592edeae9a4e0c76428cf7c1838475fe30180e42. Actual downloaded bytes must verify before use. Do not redistribute raw dataset without reviewing terms.

PetMatch provides no verified original training labels or trained artifact. This adaptation uses six animal attributes and six encoded preferences, generates explicit synthetic binary rule-agreement labels, compares XGBoost, Random Forest and KNN on dogs held out before pair generation, reserves 80 complete-case dogs outside train/test and uses the native XGBoost model for ranking. Metrics measure agreement with rules, not real compatibility; there is no claim of matching the paper's reported metrics. Unknown environment is not false and is never assumed safe; complete-case selection introduces bias. No preference is a wildcard. Children/dogs/cats present are hard constraints outside ML. Age is categorical, not invented months. Name/intake date are simulated; unknown medical facts remain unknown; no fabricated completed clinical history. PetFinder fixed status is a historical listing field, not a treatment record.

```sh
python -m pip install -r research/adoption/requirements-train.txt
python research/adoption/petmatch_pipeline.py --csv data/adoption/allDogDescriptions.csv --manifest data/adoption/petmatch80.json --out artifacts/petmatch --download
python research/adoption/petmatch_import.py --manifest data/adoption/petmatch80.json --db data/adoption/petmatch-demo-80.sqlite3 --intake-reference 2026-12-05 --apply
python -m unittest discover -s tests -p 'test_adoption_petmatch.py' -v
```

Launch the normal backend with SHELTER_DB_PATH pointing to that isolated DB, ADOPTION_EXPERIMENTAL_ENABLED=1 and ADOPTION_MODEL_DIR pointing to artifacts/petmatch. Keep manager authorization, no production DB writes or answer persistence. Use fresh output paths on repeat training; import refuses to overwrite different databases. Training, source coverage, real inference and enabled UI are pending actual CI verification.

## Historical ManyDogs notes (superseded, not active)
# Adoption research — source-verified features (not yet trained)
Full chapter supplied by owner: Gowda & Das, DOI 10.1007/978-981-96-4139-0_7, pp. 61–75. Body pp. 65,67–68,70–73 establishes K=5, 14 factor scores, column-mean imputation, StandardScaler, XGBoost, 80/20 split, SMOTE, five human categories and cosine similarity. Table 1 and Fig. 6 differ; Table 1 used as numerical reference. Table 6 counts are not actual adoption outcomes. Human thresholds, exact composite vectors, original split/parameters and model artifact remain unspecified. The abstract counts are not authoritative. Original DogID/BreedID use and resampled test figures raise leakage concerns; separate honest generalized implementation is required.

## ManyDogs
Pinned version dea6fde4439a6936f23c271005fa511a2707f95e, CC BY 4.0. Original CSV 704 rows, 210 columns, 100 C-BARQ items, 55 full 100-item rows. Verified 100-item number mapping by matching the codebook question order and wording to Morris Animal Foundation's published 14-domain scoring guide https://datacommons.morrisanimalfoundation.org/artisanal_dataset/121 . Trainability 5–7 reverse: https://public-pages-files-2025.frontiersin.org/articles/441475/file/data_sheet_1.pdf/441475_supplementary-materials_datasheets_1_pdf/1 . No unknown item converted to zero. Observed means; choose conservative >=80% of each factor (Bray et al. https://pmc.ncbi.nlm.nih.gov/articles/PMC6400848/); 75% comparison is Morris's policy. Exact pinned CSV inspected through connector and independently counted by item groups: 71 fully observed 14-factor dogs, 126 at >=80%, 230 at >=75%. These are coverage counts, not yet actual model inference evidence. Age at observation, no guardian fields. No database import yet.

```sh
python research/adoption/download_data.py --out data/adoption --source manydogs
python research/adoption/prepare_data.py --data data/adoption --seed 42 --out data/adoption/selected80.json
python research/adoption/download_data.py --out data/adoption --source human
python research/adoption/download_data.py --out data/adoption --source dog
python -m unittest discover -s tests -p 'test_adoption*.py' -v
```
Download original dog data through Figshare version API, with license/checksum verification; if not reachable, obtain cited https://figshare.com/articles/dataset/C_BARQ_survey_on_dog_behavior_and_temperament/715896/1 manually. CC-BY Wolfram mirror https://datarepository.wolframcloud.com/resources/C-BARQ-Survey/ offers CSV but raw file not verified. Human source automoto/big-five-data pinned commit 39e836104429a443d725690fd5c84d7cbf4bb317; confirmed 300-item key and 0–1 score headers; underlying IPIP data terms require review. Full source not downloaded in current network-restricted environment. Never commit raw guardian/human records. Output selected80.json is a dry-run manifest, not database import. Neither questionnaire nor ML ranking currently enabled.

## Generalized dog classifier (candidate, no real training claim)
Uses 14 named factor columns only; unique DogID required for splitting and excluded from ML. Fit train-only mean imputation, standardization and KMeans K=5; align cluster centers to paper Table 1 using Hungarian assignment in scaled space, infer semantic labels from Tables 2/6 (not author class-ID guarantee); SMOTE train only; holdout original dogs, no resampled evaluation. Save native JSON and checksummed schema/parameters, metrics and golden cases. Missing inference factors rejected; no arbitrary weights. The exact paper's identifier-inclusive pipeline is not reproduced and original hyperparameters are unknown.

```sh
python -m pip install -r research/adoption/requirements-train.txt
python research/adoption/train.py --data data/adoption --seed 42 --selected data/adoption/selected80.json --out artifacts/adoption
python research/adoption/verify_bundle.py --bundle artifacts/adoption
```
Train output directory must not already exist. Manual original data must be verified independently, placed at data/adoption/dog_training.csv and supplied with --source-sha256. Actual Figshare file/header still inaccessible locally; no fake training data used for metrics. Optional backend inference requirements are separate from ordinary cold start.

## Isolated demo DB (candidate)
```sh
python research/adoption/import_demo.py --manifest data/adoption/selected80.json --db data/adoption/manydogs-demo-80.sqlite3 --intake-reference 2026-12-05
python research/adoption/import_demo.py --manifest data/adoption/selected80.json --db data/adoption/manydogs-demo-80.sqlite3 --intake-reference 2026-12-05 --apply
```
Fresh isolated DB only; original seed/production DB is untouched. No fabricated clinical events. On first backend start, existing init/clinical/schedule rules derive tasks for unknown facts. Imported study sterilization status retained; names/intake dates synthetic and marked. Full clinical consistency and existing UI provenance not yet verified. Set SHELTER_DB_PATH to the isolated output only when launching a disposable demo. No production cutover.

## Human profiles and explicit engineering extension
```sh
python research/adoption/prepare_human.py --data data/adoption --dog-bundle artifacts/adoption --out artifacts/adoption-complete
```
300 original English items, 60 per domain. Explicit assumption: mean keyed response divided by 5 matches source score increments, then 5*score-1 maps to 0–4. Human data provides development-partition tertiles, not supervised labels; ties and no qualifying profile handled deterministically. Low E is a proxy for low emotional expression. Equal-weight five-dimensional cosine follows the directional mapping in section 5.1, not the incomplete section 5.3 formula. Table 6 is descriptive, not compatibility ground truth. Complete bundle includes and validates human profile, questionnaire and compatibility version/hash. No user records retained. Actual dataset training and API/GUI acceptance pending.


## Opt-in candidate and independent verification
The manager-only adoption API/UI is implemented but disabled by default. Requires `ADOPTION_EXPERIMENTAL_ENABLED=1`, `ADOPTION_MODEL_DIR` pointing to a verified complete bundle, and an isolated ManyDogs demo DB. The dedicated adoption-research workflow separates dataset preparation/import, human calibration, synthetic native contract, original dog training, and downstream 80-dog external inference; success of one does not establish all acceptance. Source-aware animal display notes distinguish research measurements and synthetic administrative fields. No raw participant files, answers, or production cutover. Actual enabled end-to-end, training and clinical consistency remain unverified.


## Existing showcase roster adapter (isolated candidate, 2026-12-05)

Use the existing model-only archive with a separate isolated database copy named `adoption-showcase-demo-*.sqlite3`. Explicit `ADOPTION_EXPERIMENTAL_ENABLED=1`, `ADOPTION_SHOWCASE_ENABLED=1`, `ADOPTION_SHOWCASE_ISOLATED_ACK=1` and exact `SHELTER_DB_PATH` required. Optional paired `ADOPTION_SHOWCASE_REVIEW`/`ADOPTION_SHOWCASE_REVIEW_SHA256` pin a reviewed JSON manifest with schema `adoption-showcase-review-v1`; review rows bind existing animal ID, current `fingerprint(row)`, verified Breed1 code and source, explicit eligibility, reviewer and eligibility source. No review means no recommendation, not a synthetic score. Missing age/current care facts and out-of-domain category codes block scoring. Non-dog/cat not applicable. Existing historical mode untouched. For original roster use `scripts/reconcile_showcase_roster.py` with tracked DB and Austin CSV; it only reports potential unique composite matches and active coverage, never matches by CSV row order or writes current clinical values. Model-only archive publication does not establish rights for public operational inference. Native/fixture and read-only CI pending.
