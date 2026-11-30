import sqlite3
import unittest
from agent_evaluation import evaluate, fixture
from weekly_schema import migrate_schema
import report_reversal as reversal
import chat_agent as agent

class AgentRegressionTests(unittest.TestCase):
    def test_regressions(self):
        result=evaluate()
        failures=[c for c in result['cases'] if not c['passed']]
        self.assertEqual(failures,[],str(failures))


class WorkflowEvaluationTests(unittest.TestCase):
    def test_evaluation_uses_versioned_operational_corpus_without_parent_database(self):
        import json
        import os
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        from agent_evaluation import evaluate_workflows
        corpus = json.loads((Path(__file__).resolve().parents[1] / 'tests/scenarios/hybrid_workflow_v2.json').read_text(encoding='utf-8'))
        contract = json.loads((Path(__file__).resolve().parents[1] / 'tests/scenarios/amendment_acceptance_v1.json').read_text(encoding='utf-8'))
        with tempfile.TemporaryDirectory() as directory:
            sentinel = Path(directory) / 'live.sqlite3'
            sentinel.write_bytes(b'not an evaluation database')
            with patch.dict(os.environ, {'SHELTER_DB_PATH':str(sentinel), 'GEMINI_API_KEY':'test-not-a-key','LLM_ENABLED':'1'}):
                result = evaluate_workflows()
                self.assertEqual(os.environ['SHELTER_DB_PATH'],str(sentinel))
                self.assertEqual(os.environ['GEMINI_API_KEY'],'test-not-a-key')
                self.assertEqual(sentinel.read_bytes(),b'not an evaluation database')
        self.assertEqual([c['name'].split(' · ')[0] for c in result['cases']], [c['id'] for c in corpus['cases'] if c['category']!='reversal']+[c['id'] for c in contract['workflow']])
        self.assertEqual(result['evaluation_policy'],'operational-amendment-v3-candidate')
        self.assertEqual(len(result['cases']),189)
        self.assertEqual([c for c in result['cases'] if not c['passed']],[])
        metrics = {m['name']:m for m in result['metrics']}
        self.assertEqual(metrics['Task Success Rate']['n'],189)
        self.assertEqual(metrics['Task Success Rate']['value'],100)
        self.assertEqual(metrics['Amendment Review Success Rate']['n'],40)
        self.assertEqual(metrics['Amendment Review Success Rate']['value'],100)
        self.assertEqual(metrics['LLM Invocation Rate']['value'],0)
        self.assertIsNone(metrics['Multi-intent F1']['value'])


class SharedMigrationTests(unittest.TestCase):
    def setUp(self):
        self.db = fixture()
        self.addCleanup(self.db.close)

    def task(self, tid, label):
        self.db.execute("""INSERT INTO weekly_tasks
            (task_id,animal_id,label,skill,priority,quarters,earliest,state)
            VALUES (?,1,?,'fixture',3,1,'2026-11-28','done')""", (tid,label))

    def report(self, tid, result):
        self.db.execute("INSERT INTO weekly_reports VALUES (?,1,?,'','2026-11-28T09:00:00+08:00')", (tid,result))

    def test_fresh_and_repeated_migration_preserve_data(self):
        with self.db:
            self.task('existing','更新絕育狀態')
            before = list(map(tuple,self.db.execute('SELECT * FROM weekly_tasks')))
            schema = list(map(tuple,self.db.execute("SELECT name,sql FROM sqlite_master ORDER BY name")))
            for _ in range(2):
                migrate_schema(self.db)
                agent.migrate(self.db)
            self.assertEqual(before,list(map(tuple,self.db.execute('SELECT * FROM weekly_tasks'))))
            self.assertEqual(schema,list(map(tuple,self.db.execute("SELECT name,sql FROM sqlite_master ORDER BY name"))))

    def test_upgrade_from_pre_provenance_schema(self):
        # Simulate an existing installation before the reversal migration,
        # on the disposable fixture only. Keep the original task/report rows.
        with self.db:
            self.task('old','絕育手術')
            self.report('old','done')
            self.task('followup:old','更新絕育狀態')
            before = list(map(tuple,self.db.execute('SELECT * FROM weekly_tasks ORDER BY task_id')))
            reports = list(map(tuple,self.db.execute('SELECT * FROM weekly_reports')))
            for name in ('weekly_report_provenance_cleanup', *('weekly_clinical_version_'+f for f in reversal.FIELDS)):
                self.db.execute('DROP TRIGGER '+name)
            for name in ('weekly_report_effects','weekly_report_dependencies','weekly_report_owned_tasks',
                         'weekly_retained_dependencies','weekly_clinical_versions'):
                self.db.execute('DROP TABLE '+name)
            migrate_schema(self.db)
            migrate_schema(self.db)
            self.assertEqual(before,list(map(tuple,self.db.execute('SELECT * FROM weekly_tasks ORDER BY task_id'))))
            self.assertEqual(reports,list(map(tuple,self.db.execute('SELECT * FROM weekly_reports'))))
            self.assertTrue(reversal.from_surgery(self.db,'followup:old'))

    def test_legacy_agent_migration_is_atomic_and_retryable(self):
        with self.db:
            self.db.execute('DROP TABLE ai_chat_sessions')
            self.db.execute('DROP INDEX ai_history_session')
            self.db.execute("""CREATE TABLE ai_chat_sessions(
                user_id INTEGER NOT NULL, session_id TEXT NOT NULL, animal_id INTEGER,
                read_context TEXT, missing_json TEXT, PRIMARY KEY(user_id,session_id))""")
            self.db.execute("INSERT INTO ai_chat_sessions VALUES (2,'legacy',1,'prior',NULL)")
        original = list(map(tuple, self.db.execute('PRAGMA table_info(ai_chat_sessions)')))

        def deny_index(action, name, *_):
            if action == sqlite3.SQLITE_CREATE_INDEX and name == 'ai_history_session':
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        self.db.set_authorizer(deny_index)
        try:
            with self.assertRaises(sqlite3.DatabaseError):
                agent.migrate(self.db)
        finally:
            self.db.set_authorizer(None)
        self.assertEqual(original, list(map(tuple, self.db.execute('PRAGMA table_info(ai_chat_sessions)'))))
        for _ in range(2):
            agent.migrate(self.db)
        session = self.db.execute('SELECT * FROM ai_chat_sessions').fetchone()
        self.assertEqual((session['animal_id'], session['read_context'], session['session_version'],
                          session['dialogue_state']), (1, 'prior', 0, 'IDLE'))
        self.assertIn('ai_history_session',
                      {row['name'] for row in self.db.execute('PRAGMA index_list(ai_action_history)')})
        self.assertEqual(self.db.execute('PRAGMA integrity_check').fetchone()[0], 'ok')

    def test_sterilization_provenance_existing_and_multiple_sources(self):
        with self.db:
            self.task('assessment','評估絕育安排')
            self.report('assessment','already')
            self.task('surgery','絕育手術')
            self.report('surgery','done')
            self.task('update','更新絕育狀態')
            reversal.link(self.db,'assessment','update',created=True)
            self.assertFalse(reversal.from_surgery(self.db,'update'))
            reversal.link(self.db,'surgery','update')
            self.assertTrue(reversal.from_surgery(self.db,'update'))
            self.assertTrue(reversal.from_surgery(self.db,'carry:update'))
            migrate_schema(self.db)
            self.assertEqual(2,self.db.execute(
                "SELECT COUNT(*) FROM weekly_report_dependencies WHERE child_id='update'").fetchone()[0])
            self.assertTrue(reversal.from_surgery(self.db,'update'))
            self.db.execute("DELETE FROM weekly_reports WHERE task_id='surgery'")
            self.assertFalse(reversal.from_surgery(self.db,'update'))

class SemanticClassificationTests(unittest.TestCase):
    def test_valid_and_non_report_choices(self):
        import care_dialogue as cd
        pairs=[('健康問題追蹤','improving')]
        self.assertEqual(cd.validate_classification({'intent':'REPORT','selections':[0],'needs_clarification':False},pairs),pairs)
        for intent in ('QUERY','GUIDE','HYPOTHETICAL','WITHDRAW','CORRECT','CANCEL_DRAFT','UNCERTAIN'):
            self.assertEqual(cd.validate_classification({'intent':intent,'selections':[0],'needs_clarification':False},pairs),[])
        self.assertEqual(cd.validate_classification({'intent':'REPORT','selections':[0],'needs_clarification':True},pairs),[])

    def test_reject_malformed_or_unauthorized_selection(self):
        import care_dialogue as cd
        from unittest.mock import patch
        pairs=[('健康問題追蹤','improving')]
        base={'intent':'REPORT','selections':[0],'needs_clarification':False}
        for extra in ({'intent':'OTHER'},{'selections':[1]},{'selections':[True]},{'selections':['0']},{'selections':[0,0]},{'needs_clarification':'false'},{'task_id':'private'}):
            with self.subTest(extra=extra),self.assertRaises(ValueError):
                cd.validate_classification({**base,**extra},pairs)
        for error in ('rate_limited','network_error','invalid_response','disabled'):
            with patch('llm_service.generate_tool',return_value=(None,error)):
                self.assertEqual(cd.model_choice(None,'仍須繼續觀察',pairs),[])

if __name__=='__main__':
    unittest.main()
