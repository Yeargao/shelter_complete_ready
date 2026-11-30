import unittest
import test_recovery_v4 as v4
import care_recovery as service
import recovery_projection as projection

class AggregateProjectionTests(unittest.TestCase):
    def setUp(self):
        self.fixture=v4.V4Tests();self.fixture.setUp();self.addCleanup(self.fixture.doCleanups);self.db=self.fixture.db
    def test_reports_facts_requests_notifications_and_fields(self):
        with self.db:
            rid,fid,key=self.fixture.attested();before=projection.version(self.db,1)
            c=service.request_correction(self.db,'d',42,7,'correction','核對')
            self.fixture.new_task('notice');service.notify_cancel(self.db,rid,self.fixture.task('notice'))
            p=projection.verify(self.db,1,True);self.assertTrue(p['matches']);self.assertEqual(p['metrics']['pending_corrections'],1);self.assertEqual(p['metrics']['unread_notifications'],1)
            service.decide(self.db,c['request_id'],1,True,'rejected','核對')
            service.acknowledge(self.db,8,service.notifications(self.db,8)[0]['notification_id'])
            p=projection.verify(self.db,1,True);self.assertTrue(p['matches']);self.assertEqual(p['metrics']['pending_corrections'],0);self.assertEqual(p['metrics']['unread_notifications'],0)
            earlier=projection.replay(self.db,1,before)['rows'];self.assertFalse(earlier['weekly_correction_requests']);self.assertEqual(earlier['animals'][0]['vaccinated'],'yes')
            self.assertFalse(projection.replay(self.db,2)['rows']['weekly_correction_requests'])
    def test_metadata_projection_excludes_notes(self):
        with self.db:
            rid,fid,key=self.fixture.attested();r=projection.replay(self.db,1)['rows']
            self.assertNotIn('note',r['weekly_report_instances'][0]);self.assertNotIn('payload',r['weekly_care_facts'][0])
            self.assertNotIn('name',r['animals'][0])
    def test_field_drift_detected(self):
        with self.db:
            self.db.execute('DROP TRIGGER weekly_projection_animals_update');self.db.execute("UPDATE animals SET health_status='injured' WHERE id=1")
            self.assertIn('animals',projection.verify(self.db,1,True)['differences'])

if __name__=='__main__':unittest.main()
