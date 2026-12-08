"""Actual photo-free staff write during solver, on disposable mixed fixture."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
import sqlite3
from measure_resource_app import DB,DAY,MODE,call,login,sample
from measure_resource_mixed_load import observe_child,QUESTIONS

def scalar(sql,args=()):
    with closing(sqlite3.connect(DB)) as db:
        return db.execute(sql,args).fetchone()[0]

def main():
    assert MODE=='overlap'
    manager=login('01');staff=login('02');other=login('03')
    path='/api/schedule/tasks/resource-load-care/report'
    aid=scalar("SELECT animal_id FROM weekly_tasks WHERE task_id='resource-load-care'")
    old=scalar('SELECT health_status FROM animals WHERE id=?',(aid,))
    result='injured' if old!='injured' else 'healthy'
    payload={'result':result,'expected_day':DAY}
    call('POST',path,other,payload,expected=403)
    plans=scalar('SELECT COUNT(*) FROM weekly_plans')
    before=sample()
    with ThreadPoolExecutor(max_workers=2) as pool:
        preview=pool.submit(call,'POST','/api/schedule/initial-preview',manager,None,409)
        observe_child(preview)
        receipt,care_ms=call('POST',path,staff,payload)
        assert receipt['ok'] and not preview.done(),'Care did not finish during active solver'
        detail,preview_ms=preview.result()
    assert scalar('SELECT COUNT(*) FROM weekly_plans')==plans
    assert scalar("SELECT COUNT(*) FROM weekly_reports WHERE task_id='resource-load-care'")==1
    assert scalar("SELECT state FROM weekly_tasks WHERE task_id='resource-load-care'")=='done'
    assert scalar('SELECT health_status FROM animals WHERE id=?',(aid,))==result
    ranking,ranking_ms=call('POST','/api/adoption/recommendations',manager,
        {'questionnaire_version':'adoption-priority-v1','answers':dict.fromkeys(QUESTIONS,2)})
    row=next(x for x in ranking['recommendations'] if x['animal_id']==aid)
    assert row['health']==result
    assert ranking['recommendations']==sorted(ranking['recommendations'],key=lambda x:(-x['predicted_adoption_speed'],x['animal_id']))
    call('POST',path,staff,payload)
    assert scalar("SELECT COUNT(*) FROM weekly_reports WHERE task_id='resource-load-care'")==1
    new,new_ms=call('POST','/api/schedule/preview?week='+DAY+'&rolling=true&strategy=global&priority_policy=coverage_first',manager)
    assert new['solver_status'] in ('OPTIMAL','FEASIBLE') and new['plan_id']
    call('POST','/api/schedule/apply/'+new['plan_id'],manager)
    assert scalar("SELECT COUNT(*) FROM weekly_reports WHERE task_id='resource-load-care'")==1
    assert scalar("SELECT state FROM weekly_tasks WHERE task_id='resource-load-care'")=='done'
    after=sample()
    assert after['events']['oom']==after['events']['oom_kill']==0
    print(json.dumps(dict(scope='photo-free care overlap, stale initial plan rejected, replan/apply, current ranking and RBAC',
        care_ms=care_ms,stale_preview_ms=preview_ms,current_ranking_ms=ranking_ms,manual_replan_ms=new_ms,before=before,after=after),ensure_ascii=False))
if __name__=='__main__':main()
