# Adoption research — readiness increment (not trained)

Source paper: https://link.springer.com/chapter/10.1007/978-981-96-4139-0_7 . The abstract claims five dog groups but lists seven; human labels are Calm Leader, Conscientious Organizer, Creative Thinker and Overcontrolled. It describes K-means, XGBoost and mapping, but the subscription chapter and actual mapping, feature set and parameters have not been obtained. No verified author model. Do not fabricate either a questionnaire or compatibility matrix.

ManyDogs source: https://github.com/ManyDogsProject/md1_data/tree/dea6fde4439a6936f23c271005fa511a2707f95e (CC BY 4.0; DOI 10.5334/jopd.109). Full CSV was inspected through GitHub on 2026-12-05 Asia/Taipei: 704 rows, 210 columns, 704 unique subject IDs, 100 C-BARQ items, 55 rows with all 100 nonmissing (case-insensitive NA and Not observed), 546 with all 8 training items. These are coverage diagnostics, not proof of inference eligibility. Breed is missing in 332 rows, sex in 3, age in 26, desexed in 3. The 80-dog full-questionnaire condition is not met; the actual required feature subset is not established.

From repo root (Python standard library):
```sh
python research/adoption/audit_manydogs.py --data data/adoption --download
python -m unittest discover -s tests -p test_adoption_readiness.py -v
```
The audit pins Git blob hashes, computes SHA256, and outputs aggregate counts only. Exit 2 means insufficient complete rows for the selected raw items; no database changes. Explicit --features is diagnostic only, not a validated model mapping. Do not commit downloaded guardian information.

Training data cited by paper: https://figshare.com/articles/dataset/C_BARQ_survey_on_dog_behavior_and_temperament/715896/1 ; a CC-BY mirror describes 12,059 rows and 16 columns at https://datarepository.wolframcloud.com/resources/C-BARQ-Survey/ . Human data: https://github.com/automoto/big-five-data (IPIP-NEO-300 scores and scoring keys). Exact source files and feature mapping still require validation. Training, import, model bundle and recommendations are NOT implemented in this increment. Both endpoints intentionally return 503 to authenticated managers; no applicant answers stored and no model/DB calls. Staff have no access. This is not a production-release candidate.
