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
