import json
from datetime import date
from pathlib import Path
import sys
import unittest
from fastapi import HTTPException
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from resource_solver_transport import encode_inputs,execute,decode_result,measured_reserve_mib,TASK_FIELDS

class SolverTransport(unittest.TestCase):
    def setUp(self):
        self.day='2026-12-08'
        self.task=dict(zip(TASK_FIELDS,['t',4,'pending',0,None,None,None,1,self.day,'care',None,1,None,'dog','task']))
        self.task['photo_url']='data:image/jpeg;base64,'+'X'*100000
        self.shift={'attending':True,'skills':['care'],'photo':'private','limits':12}
    def payload(self,**kwargs):
        return encode_inputs([self.task],{3:{'private':'data'}},{(3,self.day):self.shift},[self.day],'coverage_first',6,{},today=date.fromisoformat(self.day),windows=lambda s:[(36,46),(54,68)],daily_limit=lambda s:s['limits'],**kwargs)
    def test_projection(self):
        p=self.payload();self.assertNotIn('photo_url',p['tasks'][0]);self.assertNotIn('private',json.dumps(p));self.assertEqual(p['workers'],[3]);self.assertEqual(p['shifts'][0][2]['limit'],12)
    def test_roundtrip(self):
        def solve(tasks,workers,shifts,days,policy,limit,diagnostics,**ctx):
            self.assertEqual(list(workers),[3]);self.assertEqual(ctx['today']().isoformat(),self.day)
            s=shifts[3,self.day];self.assertEqual(ctx['windows'](s),[(36,46),(54,68)]);self.assertEqual(ctx['daily_limit'](s),12)
            self.assertTrue(ctx['eligible'](tasks[0],s,self.day));self.assertFalse(ctx['fixed_task'](tasks[0]));self.assertEqual(ctx['placement'](tasks[0]),(None,None,None))
            diagnostics['phases']=[{'status':'FEASIBLE'}]
            return [{'task_id':'t','before':(None,None,None),'after':(3,self.day,36),'reason':None}],'FEASIBLE'
        wire=json.loads(json.dumps(execute(json.loads(json.dumps(self.payload())),solve)));diag={'scope':'global'}
        changes,status=decode_result(wire,diag);self.assertEqual(changes[0]['after'],(3,self.day,36));self.assertEqual(status,'FEASIBLE');self.assertEqual(diag['scope'],'global');self.assertEqual(diag['phases'][0]['status'],'FEASIBLE')
    def test_leave_result(self):
        r=execute(self.payload(leave_start_floor=(self.day,36)),lambda *a,**k:({'t':(3,self.day,36)},'OPTIMAL'))
        self.assertEqual(decode_result(json.loads(json.dumps(r)),{},leave=True)[0]['t'],(3,self.day,36))
    def test_http_exception(self):
        def solve(*a,**kw):raise HTTPException(409,'fixed')
        with self.assertRaises(HTTPException) as c:decode_result(execute(self.payload(),solve),{})
        self.assertEqual(c.exception.status_code,409)
    def test_invalid_placement(self):
        for p in ([True,self.day,36],[3,self.day,99],[None,self.day,36],[3,'bad',36]):
            with self.subTest(p=p),self.assertRaises(ValueError):decode_result({'changes':{'t':p},'status':'FEASIBLE','diagnostics':None},None,leave=True)
    def test_invalid_status(self):
        with self.assertRaises(ValueError):decode_result({'changes':[],'status':'FAKE','diagnostics':None},None)
    def test_bound(self):
        self.task['animal_name']='X'*(2*1024*1024)
        with self.assertRaises(ValueError):self.payload()
    def test_measured_reserve(self):
        self.assertEqual(measured_reserve_mib('256'),256)
        for value in (None,'','0','-1','1.5','4097','２'):
            with self.subTest(value=value),self.assertRaises(ValueError):measured_reserve_mib(value)

if __name__=='__main__':unittest.main(verbosity=2)
