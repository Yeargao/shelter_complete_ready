"""Independent dose evidence, preserving existing conservative blockers."""
import unittest
import test_recovery_v4 as v4
import care_recovery as service
import clinical_void as void
import clinical_record_correction as clinical
import report_history as history
import recovery_projection as projection

class IndependentDoseTests(unittest.TestCase):
    def setUp(self):
        self.fixture=v4.V4Tests();self.fixture.setUp();self.addCleanup(self.fixture.doCleanups);self.db=self.fixture.db
    def second(self,verified=True):
        self.fixture.new_task('second','疫苗施打');before=self.fixture.snap()
        self.db.execute("INSERT INTO weekly_reports VALUES ('second',8,'done','','2026-11-29T11:00:00+08:00')")
        rid=history.record_submission(self.db,'second',1,before['intake_date'],43)
        self.db.execute("INSERT INTO vaccination_records VALUES(12,1,'general','2026-11-28','2027-11-28','staff_report')")
        self.db.execute("UPDATE animals SET vaccinated='yes' WHERE id=1")
        self.db.execute("UPDATE weekly_tasks SET state='done' WHERE task_id='second'")
        service.capture_effects(self.db,'second','疫苗施打',before,self.fixture.snap(),43)
        fid=service.fact(self.db,rid)['fact_id']
        if verified:
            p=service.fact_review_preview(self.db,fid,True)
            service.review_fact(self.db,fid,1,True,'verified_performed','核對','證據B',p['fingerprint'],'verify-second')
        return fid
    def setup_doses(self,verified=True):
        rid,fid,key=self.fixture.attested();second=self.second(verified)
        p=service.fact_review_preview(self.db,fid,True)
        service.review_fact(self.db,fid,1,True,'disputed','誤報','證據A',p['fingerprint'],'dispute-first')
        return rid,fid,key,second
    def preview(self,fid):return void.preview(self.db,fid,True,service)
    def apply(self,fid,p):return void.apply(self.db,fid,True,1,'誤報','證據A',p['fingerprint'],'void-first',service)
    def test_preserve_independent_verified_dose(self):
        with self.db:
            rid,fid,key,second=self.setup_doses();p=self.preview(fid)
            self.assertEqual(p['blockers'],[]);self.assertEqual([d['key'] for d in p['preserved_independent_doses']],[{'id':12}]);self.assertEqual(p['clinical_changes'],{})
            self.apply(fid,p);self.assertIsNone(clinical.get_row(self.db,'vaccination_records',key));self.assertIsNotNone(clinical.get_row(self.db,'vaccination_records',{'id':12}))
            self.assertEqual(service.field_snapshot(self.db,1)['fields']['vaccinated'],'yes');self.assertTrue(projection.verify(self.db,1,True)['matches'])
    def test_unverified_second_dose_blocks(self):
        with self.db:
            _,fid,_,_=self.setup_doses(False);self.assertIn('other_clinical_rows:vaccination_records',self.preview(fid)['blockers'])
    def test_changed_other_dose_blocks_and_stales(self):
        with self.db:
            _,fid,_,_=self.setup_doses();p=self.preview(fid);self.db.execute("UPDATE vaccination_records SET next_due_date='2027-11-25' WHERE id=12")
            self.assertTrue(self.preview(fid)['blockers'])
            with self.assertRaises(ValueError):self.apply(fid,p)
    def test_dependent_second_report_not_independent_for_cancellation(self):
        with self.db:
            _,fid,_,_=self.setup_doses();history.record_dependency(self.db,'d','second','second',True)
            self.assertIn('dependent_task:second',self.preview(fid)['blockers'])
