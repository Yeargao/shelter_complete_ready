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

if __name__=='__main__':
    unittest.main()
