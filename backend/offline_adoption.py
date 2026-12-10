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


def saved(db, animal):
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (TABLE,)).fetchone():
        return {'status': 'unanalysed'}
    row = db.execute(f'SELECT * FROM {TABLE} WHERE animal_id=?', (animal['id'],)).fetchone()
    if row is None:
        return {'status': 'unanalysed'}
    result = dict(row)
    if result['model_sha256'] != MODEL_SHA or result['input_sha256'] != digest(values(db, animal)):
        result['status'] = 'stale'
    for field in ('feature_json', 'contributions_json'):
        result[field] = json.loads(result[field]) if result[field] is not None else None
    return result


class SavedShowcase:
    """Keep the synthetic eligibility policy independent of saved scores."""

    def public_questionnaire(self):
        from types import SimpleNamespace
        from bifor_showcase_seed import SyntheticShowcaseAdoptionService

        metadata = SimpleNamespace(manifest={'model_version': f'offline:{MODEL_SHA[:12]}'})
        return SyntheticShowcaseAdoptionService(metadata).public_questionnaire()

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
            score = analysis.get('score') if status == 'analyzed' else None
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
            if browse and (not visual or (eligible and known_care)) and (score is None or not eligible) and not any(
                item[field] == disallowed and not accepted[question]
                for field, _, disallowed, question in CARE_RULES
            ):
                unranked.append(dict(detail, animal_id=aid, predicted_adoption_speed=None))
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
