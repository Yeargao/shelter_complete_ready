"""Regression on the original pinned synthetic analysis fixture, not live data."""
from collections import Counter
from contextlib import closing
import hashlib
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'backend'), str(ROOT / 'scripts')]
from adoption_priority_policy import QUESTIONS
from offline_adoption import SavedShowcase, saved
from offline_analysis import TABLE, backup


@unittest.skipUnless(os.getenv('SHELTER_TEST_HISTORICAL_ANALYSIS_DB'), 'Pinned original historical analysis fixture required')
class HistoricalAdoptionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.source = Path(os.environ['SHELTER_TEST_HISTORICAL_ANALYSIS_DB']).resolve(strict=True)
        self.sha = hashlib.sha256(self.source.read_bytes()).hexdigest()
        self.assertEqual(self.sha, '9b08ecd3581a62341aa19c69e444e6d6a5dc0b3e8df86fe4a2ebb240ee375984')
        self.path = backup(self.source, Path(self.tmp.name) / 'demo.sqlite3')
        self.db = sqlite3.connect(self.path)
        self.db.row_factory = sqlite3.Row
        self.addCleanup(self.db.close)
        self.aid = self.db.execute('SELECT MIN(id) FROM animals').fetchone()[0]

    def analysis(self, aid=None):
        animal = self.db.execute('SELECT * FROM animals WHERE id=?', (aid or self.aid,)).fetchone()
        return saved(self.db, animal)

    def test_feature_changes_preserve_exact_original_score_and_shap(self):
        before = self.analysis()
        self.db.execute('UPDATE animals SET age_months=age_months+1 WHERE id=?', (self.aid,))
        after = self.analysis()
        self.assertEqual(after['status'], 'stale')
        for key in ('score', 'feature_json', 'contributions_json', 'analyzed_at', 'input_sha256'):
            self.assertEqual(after[key], before[key])
        self.assertIn('未重新預測', after['reason'])

    def test_new_stay_or_changed_source_never_reuses_analysis(self):
        self.db.execute("UPDATE animals SET intake_date='2099-01-01' WHERE id=?", (self.aid,))
        self.assertEqual(self.analysis(), {'status': 'unanalysed'})
        self.db.rollback()
        self.db.execute("UPDATE bifor_showcase_source SET source_id=source_id||'-changed' WHERE animal_id=?", (self.aid,))
        self.assertEqual(self.analysis(), {'status': 'unanalysed'})
        animal = dict(self.db.execute('SELECT * FROM animals WHERE id=?', (self.aid,)).fetchone())
        animal['id'] = 999999
        self.assertEqual(saved(self.db, animal), {'status': 'unanalysed'})

    def test_wrong_model_or_feature_digest_never_reuses_analysis(self):
        self.db.execute(f'UPDATE {TABLE} SET model_sha256=? WHERE animal_id=?', ('0'*64, self.aid))
        self.assertEqual(self.analysis(), {'status': 'unanalysed'})
        self.db.rollback()
        self.db.execute(f'UPDATE {TABLE} SET feature_sha256=? WHERE animal_id=?', ('0'*64, self.aid))
        self.db.execute('UPDATE animals SET age_months=age_months+1 WHERE id=?', (self.aid,))
        self.assertEqual(self.analysis(), {'status': 'unanalysed'})

    def test_v8_projection_preserves_80_scores_without_reprediction(self):
        old = {r['id']: saved(self.db, r) for r in self.db.execute('SELECT * FROM animals')}
        healthy = [r[0] for r in self.db.execute("SELECT id FROM animals WHERE health_status='healthy' ORDER BY id")]
        sterilized = [r[0] for r in self.db.execute("SELECT id FROM animals WHERE sterilized='yes' ORDER BY id")]
        self.db.executemany("UPDATE animals SET health_status='injured' WHERE id=?", [(a,) for a in healthy[:24]])
        self.db.executemany("UPDATE animals SET health_status='needs_review' WHERE id=?", [(a,) for a in healthy[24:48]])
        self.db.executemany("UPDATE animals SET sterilized='no' WHERE id=?", [(a,) for a in sterilized[:27]])
        new = {r['id']: saved(self.db, r) for r in self.db.execute('SELECT * FROM animals')}
        self.assertEqual(Counter(r['status'] for r in new.values()), {'stale': 51, 'analyzed': 29})
        for aid in old:
            self.assertEqual(new[aid]['score'], old[aid]['score'])
            self.assertEqual(new[aid]['contributions_json'], old[aid]['contributions_json'])
        self.assertEqual(hashlib.sha256(self.source.read_bytes()).hexdigest(), self.sha)

    def test_browse_reuses_stale_score_but_current_eligibility_remains(self):
        before = self.analysis()['score']
        self.db.execute('UPDATE animals SET age_months=age_months+1 WHERE id=?', (self.aid,))
        answers = dict.fromkeys(QUESTIONS, 2)
        service = SavedShowcase()
        def item(**kw):
            return next((r for r in service.recommendations(self.db, answers, **kw)['recommendations'] if r['animal_id']==self.aid), None)
        self.assertEqual(item()['predicted_adoption_speed'], before)
        self.assertEqual(item()['analysis_status'], 'stale')
        self.db.execute("UPDATE animals SET health_status='needs_review' WHERE id=?", (self.aid,))
        self.assertIsNone(item())
        self.assertIsNone(item(browse=True, visual=True))
        self.assertEqual(item(browse=True)['predicted_adoption_speed'], before)
        self.assertEqual(item(browse=True)['analysis_status'], 'stale')


if __name__ == '__main__':
    unittest.main()
