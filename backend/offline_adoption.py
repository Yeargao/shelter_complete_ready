"""Read saved adoption analysis without opening model assets."""
import hashlib
import json

from adoption_showcase import MODEL_SHA

TABLE = 'offline_adoption_analysis'
MODEL_INPUTS = ('species', 'breed', 'age_months', 'sex', 'health_status',
                'vaccinated', 'dewormed', 'sterilized')


def digest(values):
    return hashlib.sha256(json.dumps(values, ensure_ascii=False, sort_keys=True,
                                     separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def values(db, animal):
    source = None
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='bifor_showcase_source'").fetchone():
        row = db.execute('SELECT * FROM bifor_showcase_source WHERE animal_id=?',
                         (animal['id'],)).fetchone()
        if row is not None:
            source = dict(row)
    return {
        'animal': animal['id'],
        'intake': animal['intake_date'],
        'source': source,
        'inputs': {key: animal[key] for key in MODEL_INPUTS},
    }


def historical_input_matches(db, animal, result):
    """Reconstruct the original synthetic input, retaining the current stay/source.

    The old release already binds ID, intake, full source provenance and original
    model inputs in input_sha256. Never relax that binding for real rosters.
    """
    from adoption_speed import FLAGS, FEATURES, validate_profile
    from bifor_showcase_seed import BREED, BREED_CODE, SCHEMA

    try:
        current = values(db, animal)
        source = current['source']
        if not source or source['synthetic_rule'] != SCHEMA or source['breed_code'] != BREED_CODE:
            return False
        marker = db.execute('SELECT schema,model_sha256 FROM bifor_showcase_marker').fetchall()
        if len(marker) != 1 or tuple(marker[0]) != (SCHEMA, MODEL_SHA):
            return False
        features = json.loads(result['feature_json'])
        validate_profile(features)
        if set(features) != set(FEATURES) or features['Type'] != 1 or features['Breed1'] != BREED_CODE:
            return False
        if digest(features) != result['feature_sha256']:
            return False
        current['inputs'] = {
            'species': 'dog', 'breed': BREED, 'age_months': features['Age'],
            'sex': {1: 'male', 2: 'female'}[features['Gender']],
            'health_status': {1: 'healthy', 2: 'injured'}[features['Health']],
            'vaccinated': FLAGS[features['Vaccinated']],
            'dewormed': FLAGS[features['Dewormed']],
            'sterilized': FLAGS[features['Sterilized']],
        }
        return digest(current) == result['input_sha256']
    except (KeyError, TypeError, ValueError):
        return False


def saved(db, animal):
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (TABLE,)).fetchone():
        return {'status': 'unanalysed'}
    row = db.execute(f'SELECT * FROM {TABLE} WHERE animal_id=?', (animal['id'],)).fetchone()
    if row is None:
        return {'status': 'unanalysed'}
    result = dict(row)
    if result['model_sha256'] != MODEL_SHA:
        return {'status': 'unanalysed'}
    if result['input_sha256'] != digest(values(db, animal)):
        if result['status'] == 'analyzed' and not historical_input_matches(db, animal, result):
            return {'status': 'unanalysed'}
        result['status'] = 'stale'
        if result['score'] is not None:
            result['reason'] = '展示用歷史分析：模型輸入已變更，未重新預測。'
    for field in ('feature_json', 'contributions_json'):
        result[field] = json.loads(result[field]) if result[field] is not None else None
    return result


class SavedShowcase:
    """Keep the synthetic eligibility policy independent of saved scores."""

    def public_questionnaire(self):
        from types import SimpleNamespace
        from bifor_showcase_seed import SyntheticShowcaseAdoptionService

        metadata = SimpleNamespace(manifest={'model_version': f'offline:{MODEL_SHA[:12]}'})
        config = SyntheticShowcaseAdoptionService(metadata).public_questionnaire()
        config['limitations'] = [*config['limitations'], '同一入所紀錄的展示犬可沿用歷史分數與 SHAP；stale 表示特徵已變更，並非新預測。領養條件仍依目前照護狀態。']
        return config

    def recommendations(self, db, answers, *, browse=False, visual=False):
        from adoption_priority_policy import CARE_RULES, QUESTIONS, rank_candidates
        from adoption_showcase import FIELDS
        from bifor_showcase_seed import BREED, BREED_CODE, SCHEMA, validate_showcase

        if set(answers) != set(QUESTIONS) or any(type(v) is not int or v not in (1, 2)
                                                  for v in answers.values()):
            raise ValueError('Invalid questionnaire')
        if not db.in_transaction:
            db.execute('BEGIN')
        validate_showcase(db)
        accepted = {key: value == 2 for key, value in answers.items()}
        candidates = []
        details = {}
        unranked = []
        columns = ','.join(f'a.{field}' for field in FIELDS)
        rows = db.execute(f"""
            SELECT {columns}, s.breed_code, s.synthetic_rule
              FROM animals a LEFT JOIN bifor_showcase_source s ON s.animal_id=a.id
             WHERE a.is_active=1 ORDER BY a.id
        """).fetchall()
        for row in rows:
            analysis = saved(db, row)
            status = analysis['status']
            score = analysis.get('score') if status in ('analyzed', 'stale') else None
            eligible = (row['species'] == 'dog' and row['breed'] == BREED
                        and row['breed_code'] == BREED_CODE and row['synthetic_rule'] == SCHEMA
                        and row['health_status'] in ('healthy', 'injured'))
            aid = row['id']
            detail = {key: row[key] for key in ('name', 'breed', 'age_months', 'species',
                                               'dewormed', 'vaccinated', 'sterilized', 'intake_date')}
            detail.update(health=row['health_status'], analysis_status=status)
            details[aid] = detail
            item = dict(detail, animal_id=aid, is_active=True,
                        adoption_eligible=True if eligible else None, predicted_adoption_speed=score)
            candidates.append(item)
            known_care = all(item[field] in (allowed, disallowed)
                             for field, allowed, disallowed, _ in CARE_RULES)
            # Unknown care must not hide a historical result from the plain
            # catalog, but it still excludes the animal from recommendations
            # and appearance search. Mandatory care filters remain authoritative.
            if browse and (not visual or (eligible and known_care)) and (score is None or not eligible or not known_care) and not any(
                item[field] == disallowed and not accepted[question]
                for field, _, disallowed, question in CARE_RULES
            ):
                unranked.append(dict(detail, animal_id=aid, predicted_adoption_speed=score if status == 'stale' else None))
        ranked = rank_candidates(candidates, accepted)
        recommendations = [dict(item, **details[item['animal_id']]) for item in ranked['recommendations']]
        if browse:
            ranked_ids = {item['animal_id'] for item in recommendations}
            recommendations.extend(item for item in unranked if item['animal_id'] not in ranked_ids)
            for index, item in enumerate(recommendations, 1):
                item['rank'] = index
        config = self.public_questionnaire()
        return {
            'changed': False, 'data_scope': config['data_scope'], 'model_version': config['model_version'],
            'questionnaire_version': config['questionnaire_version'], 'candidate_count': len(rows),
            'excluded_count': len(ranked['excluded_ids']), 'needs_review_count': len(ranked['needs_review_ids']),
            'limitations': config['limitations'], 'recommendations': recommendations,
        }
