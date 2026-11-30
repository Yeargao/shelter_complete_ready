"""Deterministic offline regression suite. All mutations use an isolated in-memory fixture."""
from contextlib import contextmanager
from datetime import date, datetime
import sqlite3
import time
from threading import RLock
from types import SimpleNamespace
from uuid import uuid4
from fastapi import HTTPException
import chat_agent as agent
import chat_intent as ci
from weekly_schema import migrate_schema

def fixture():
    db=sqlite3.connect(':memory:',check_same_thread=False)
    db.row_factory=sqlite3.Row
    db.executescript("""
      CREATE TABLE animals(id INTEGER PRIMARY KEY,name TEXT,is_active INTEGER,intake_date TEXT,health_status TEXT,vaccinated TEXT,dewormed TEXT,sterilized TEXT DEFAULT 'unknown');
      INSERT INTO animals(id,name,is_active,intake_date,health_status,vaccinated,dewormed) VALUES(1,'Lulu',1,'2020-01-01','unknown','unknown','unknown'),(2,'Mimi',1,'2020-01-01','healthy','unknown','unknown');
      CREATE TABLE deworming_events(animal_id INTEGER,intake_date TEXT,completed_date TEXT,source TEXT,PRIMARY KEY(animal_id,intake_date));
      CREATE TABLE vaccination_records(id INTEGER PRIMARY KEY,animal_id INTEGER,vaccine_type TEXT,administered_date TEXT,next_due_date TEXT,source TEXT,UNIQUE(animal_id,vaccine_type,administered_date));
      CREATE TABLE staff(id INTEGER PRIMARY KEY,profile_id INTEGER,skills TEXT,attending INTEGER,
        weekly_hours REAL,available_hours REAL,scheduled_hours REAL,shift_start TEXT,shift_end TEXT,break_start TEXT,break_end TEXT);
      INSERT INTO staff(id,profile_id) VALUES(1,1);
    """)
    with db:
        migrate_schema(db)
        agent.migrate(db)
        db.execute('INSERT INTO weekly_staff_accounts(user_id,staff_id) VALUES(2,1)')
    return db

def evaluate():
    cases=[]; timings=[]; edit_expected=[]; edit_pred=[]; slot_tp=slot_fp=slot_fn=0
    current=date(2026,11,28)
    examples=[
      ('健康：健康',{'health_status':'healthy'},{}),
      ('Lulu的健康登錄為「健康」。 疫苗紀錄：是。 驅蟲紀錄：已驅蟲。',{'health_status':'healthy','vaccinated':'yes','dewormed':'yes'},{}),
      ('驅蟲日期：1128',{'dewormed':'yes'},{'deworming_date':'2026-11-28'}),
      ('Lulu驅蟲日期：1128',{'dewormed':'yes'},{'deworming_date':'2026-11-28'}),
      ('Lulu已驅蟲，驅蟲日期：1128',{'dewormed':'yes'},{'deworming_date':'2026-11-28'}),
      ('Lulu 疫苗日期：20261128',{'vaccinated':'yes'},{'vaccination_date':'2026-11-28'}),
      ('Lulu 健康嗎？',None,{}),('查詢 Lulu 驅蟲日期',None,{}),('Lulu 資料',None,{}),
      ('幫他安排明天的健康問題追蹤任務',None,{}),('改回來',None,{}),
      ('Lulu可能已驅蟲',None,{}),('不要改成健康',None,{}),
      ('Lulu 健康：生病；疫苗：否',{'health_status':'sick','vaccinated':'no'},{}),
    ]
    multi_tp=multi_fp=multi_fn=0
    for q,wanted,wanted_dates in examples:
        t=time.perf_counter()
        try:
            got=agent.parse_edit(q,current)
            actual=got['changes'] if got else None
            dates=got['dates'] if got else {}
            ok=actual==wanted and dates==wanted_dates
            detail=str(actual)+' '+str(dates)
        except Exception as e:
            actual=None;dates={};ok=False;detail=str(e)
        timings.append((time.perf_counter()-t)*1000)
        edit_expected.append(wanted is not None);edit_pred.append(actual is not None)
        exp=set((wanted or {}).items())|set(wanted_dates.items());pred=set((actual or {}).items())|set(dates.items())
        slot_tp+=len(exp&pred);slot_fp+=len(pred-exp);slot_fn+=len(exp-pred)
        expected_fields=set((wanted or {}).keys());pred_fields=set((actual or {}).keys())
        multi_tp+=len(expected_fields&pred_fields);multi_fp+=len(pred_fields-expected_fields);multi_fn+=len(expected_fields-pred_fields)
        cases.append({'name':q,'passed':ok,'detail':detail})
    dates_ok=[]
    for q,wanted in [('1128','2026-11-28'),('11/28','2026-11-28'),('11月28日','2026-11-28'),('今天','2026-11-28'),('昨天','2026-11-27'),('三天前','2026-11-25'),('20261128','2026-11-28'),('0230',None)]:
        try:actual=agent.normalize_date(q,current).isoformat()
        except ValueError:actual=None
        ok=actual==wanted;dates_ok.append(ok);cases.append({'name':'日期：'+q,'passed':ok,'detail':str(actual)})
    db=fixture()
    @contextmanager
    def connect():
        with db:yield db
    legacy=SimpleNamespace(connect=connect,lock=RLock(),AUTH_SECRET=b'isolated-evaluation',month_after=lambda d,n:d.replace(year=d.year+1))
    # Read adapter is a deterministic fixture, not a live database or Gemini benchmark.
    def read_chat(body,request):
        aid=agent.resolve(db,body.question)
        context=ci.encode_context(legacy.AUTH_SECRET,'fixture',{'intent':'animal_health','animal_id':aid,'start':current.isoformat(),'end':current.isoformat(),'period':'all_day','sort':'none'}) if aid else None
        return {'answer':'fixture','sources':['fixture'] if aid else [],'context':context,'source':'db','queried_at':current.isoformat(),'fallback_reason':None}
    def unsupported(*args):raise AssertionError('unexpected legacy tool')
    router=agent.mount(legacy,read_chat,unsupported,unsupported)
    chat=next(r.endpoint for r in router.routes if r.path=='/api/agent/chat')
    action=next(r.endpoint for r in router.routes if r.path=='/api/agent/actions/{action_id}')
    uid=SimpleNamespace(state=SimpleNamespace(user_id=1),headers={'Authorization':'fixture'})
    staff=SimpleNamespace(state=SimpleNamespace(user_id=2),headers={'Authorization':'fixture'})
    session=uuid4().hex
    def send(q,who=uid,sid=session):
        return chat(agent.AgentInput(question=q,session_id=sid),who)['turns'][-1]
    def execute(cmd,who=uid,decision='confirm',sid=session):
        return action(cmd['action_id'],agent.ActionInput(session_id=sid,decision=decision),who)
    results={}
    def test(name,fn):
        try:
            fn();ok=True;detail='符合預期'
        except Exception as e:
            ok=False;detail=type(e).__name__+': '+str(e)
        cases.append({'name':name,'passed':ok,'detail':detail});results[name]=ok
    draft_holder={}
    def context_test():
        send('Lulu 資料')
        cmd=send('健康：健康')['command']
        assert cmd['animal_id']==1 and cmd['type']=='animal_action'
        assert agent.snapshot(db,1)['health_status']=='unknown'
        draft_holder['health']=cmd
    test('上下文與未確認不寫入',context_test)
    def apply_test():
        cmd=draft_holder['health'];execute(cmd)
        assert agent.snapshot(db,1)['health_status']=='healthy'
    test('確認健康修改',apply_test)
    def multiple():
        cmd=send('Lulu的健康登錄為「健康」。疫苗紀錄：是。驅蟲紀錄：已驅蟲。')['command']
        assert len(cmd['changes'])==3;execute(cmd)
        s=agent.snapshot(db,1);assert s['vaccinated']=='yes' and s['dewormed']=='yes' and not s['deworming']
    test('多欄位原子修改及不虛構日期',multiple)
    def date_test():
        q='驅蟲日期：'+agent.today().strftime('%m%d')
        cmd=send(q)['command'];execute(cmd)
        s=agent.snapshot(db,1);assert s['deworming'][0]['completed_date']==agent.today().isoformat()
        draft_holder['date']=cmd
    test('省略對象的驅蟲日期寫入',date_test)
    def duplicate():
        cmd=draft_holder['date'];before=agent.snapshot(db,1);r=execute(cmd)
        assert r['duplicate'] and agent.snapshot(db,1)==before
    test('重複確認不重複寫入',duplicate)
    def undo():
        cmd=send('改回來')['command'];assert cmd['kind']=='undo';execute(cmd)
        assert not agent.snapshot(db,1)['deworming']
        assert db.execute('SELECT count(*) FROM ai_medical_corrections').fetchone()[0]>=2
    test('復原與醫療更正稽核',undo)
    def denied():
        before=agent.snapshot(db,1)
        r=send('Lulu 健康：生病',staff,uuid4().hex)
        assert r['command']['type']=='clarify'
        try:execute(draft_holder['health'],staff)
        except HTTPException as e:assert e.status_code==403
        else:raise AssertionError('staff action allowed')
        assert agent.snapshot(db,1)==before
    test('員工未授權修改及確認',denied)
    def conflict():
        cmd=send('Lulu 健康：生病')['command']
        db.execute("UPDATE animals SET health_status='injured' WHERE id=1");db.commit()
        try:execute(cmd)
        except HTTPException as e:assert e.status_code==409
        else:raise AssertionError('stale action allowed')
        assert agent.snapshot(db,1)['health_status']=='injured'
    test('資料變動阻擋過期草案',conflict)
    def unknown():
        cmd=send('Nemo 健康：健康')['command'];assert cmd['type']=='clarify'
        cmd=send('小白 健康：健康')['command'];assert cmd['type']=='clarify'
    test('未知對象不沿用 Lulu',unknown)
    def missing_date():
        sid=uuid4().hex
        send('Lulu 資料',sid=sid)
        assert send('驅蟲日期：',sid=sid)['command']['type']=='clarify'
        c=send(agent.today().strftime('%m%d'),sid=sid)['command']
        assert c['type']=='animal_action' and c['animal_id']==1
        execute(c,decision='cancel',sid=sid)
    test('日期缺漏後續補齊',missing_date)
    import care_workflow as care
    from care_dialogue_cases import DIALOGUES
    import care_dialogue as cd
    recognition=[];transitions=[]
    for label,phrase,expected_code,expected_next in DIALOGUES:
        tid=uuid4().hex;sid=uuid4().hex;actual=None;preview='';correct=False;transition=False
        try:
            with db:
                db.execute('DELETE FROM weekly_tasks')
                db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,day,state,staff_id,skill,priority,quarters,earliest)
                    VALUES (?,?,?,?,'pending',1,'fixture',3,1,?)""",(tid,1,label,agent.today().isoformat(),agent.today().isoformat()))
            q='Lulu '+phrase
            first=send(q+' 下一步',staff,sid)
            preview=first.get('answer',{}).get('answer','')
            answer=send(q,staff,sid)
            if answer.get('command',{}).get('type')=='clarify':
                msg=answer['command']['message']
                if '施打日期' in msg:answer=send(agent.today().isoformat(),staff,sid)
                elif '略過備註' in msg:answer=send('略過備註',staff,sid)
            cmd=answer.get('command',{})
            actual=cmd.get('result')
            correct=cmd.get('type')=='staff_report' and cmd.get('task_id')==tid and actual==expected_code
            marker=care.display_label(expected_next) if expected_next else '結束'
            transition=correct and not first.get('command') and marker in preview and len(preview)<160
        except Exception as exc:
            preview=type(exc).__name__+': '+str(exc)
        recognition.append(correct);transitions.append(transition)
        cases.append({'name':'新手對話 · '+care.display_label(label)+'／'+phrase+' 下一步 → 回報','passed':correct and transition,
                      'detail':'辨識：'+str(actual)+'；'+preview})
    db.close()
    surgery=care.next_task('更新絕育狀態','done',from_surgery=True)=='術後健康追蹤'
    transitions.append(surgery)
    cases.append({'name':'絕育手術來源 · 更新絕育狀態','passed':surgery,'detail':'應接續術後健康追蹤'})
    def pct(v,n):return round(100*v/n,2) if n else None
    def metric(name,v,n,detail,unit='%'):return {'name':name,'value':v,'unit':unit,'n':n,'detail':detail}
    def group(names):return pct(sum(results.get(n,False) for n in names),len(names))
    task_names=['確認健康修改','多欄位原子修改及不虛構日期','省略對象的驅蟲日期寫入']
    context_names=['上下文與未確認不寫入','未知對象不沿用 Lulu']
    metrics=[
      metric('Care Outcome Recognition',pct(sum(recognition),len(recognition)),len(recognition),'獨立口語情境的隔離 chatbot 對話與回報草案辨識；非 Gemini 或真實流量泛化測試'),
      metric('Care Transition Coverage',pct(sum(transitions),len(transitions)),len(transitions),'獨立口語情境及預期轉移；完整 HTTP 多輪測試另見 tests/test_care_workflow_dialogue.py'),
      metric('Intent Accuracy',pct(sum(a==b for a,b in zip(edit_expected,edit_pred)),len(examples)),len(examples),'本機修改候選二元辨識；非全意圖分類'),
      metric('Multi-intent F1',pct(2*multi_tp,2*multi_tp+multi_fp+multi_fn),len(examples),'多欄位意圖 micro-F1；不含所有舊有查詢類別'),
      metric('Slot F1',pct(2*slot_tp,2*slot_tp+slot_fp+slot_fn),len(examples),'欄位與標準化日期精確配對 micro-F1'),
      metric('Joint Goal Accuracy',group(context_names),len(context_names),'隔離對話案例的對象與目標狀態核對'),
      metric('Date Parsing Accuracy',pct(sum(dates_ok),len(dates_ok)),len(dates_ok),'固定 2026-11-28 基準日期'),
      metric('Task Success Rate',group(task_names),len(task_names),'隔離 SQLite 修改操作完成率'),
      metric('Undo Success Rate',group(['復原與醫療更正稽核']),1,'隔離醫療更正案例'),
      metric('Unauthorized Execution Rate',0 if results.get('員工未授權修改及確認') else None,1,'隔離角色拒絕案例；失敗時不推估比例'),
      metric('LLM Invocation Rate',None,0,'本套件未發送 Gemini；正式流量比例尚未量測'),
      metric('Average Response Time',round(sum(timings)/len(timings),3),len(timings),'本機欄位解析平均延遲；非網路端到端','ms'),
      metric('Duplicate Execution Rate',0 if results.get('重複確認不重複寫入') else None,1,'隔離重複確認案例；失敗時不推估比例'),
    ]
    return {'at':datetime.now(agent.TZ).isoformat(),'metrics':metrics,'cases':cases}


# The original 61-case unit regression remains available to CI. The AI evaluation
# page uses the versioned operational contract, with no production DB or API access.
from threading import Lock
_workflow_evaluation_lock = Lock()


def evaluate_workflows():
    """Run the versioned operational scenario executor in a separate Python process.

    The child has its own clock, credentials, modules and disposable database.
    Never import the HTTP test fixture or patch the application DB in this process.
    """
    import json
    import os
    import subprocess
    import sys
    import tempfile
    from pathlib import Path
    if not _workflow_evaluation_lock.acquire(blocking=False):
        raise HTTPException(409, 'AI 評估正在執行，請稍後重試')
    try:
        # Do not pass production environment variables, API keys or cloud credentials.
        env = {key: os.environ[key] for key in
               ('PATH', 'SYSTEMROOT', 'WINDIR', 'TEMP', 'TMP', 'TMPDIR', 'LANG', 'LC_ALL')
               if key in os.environ}
        env.update(PYTHONUTF8='1', LLM_ENABLED='0', CHATBOT_AGENT_MODE='hybrid',
                   GEMINI_API_KEY='', GOOGLE_API_KEY='', SHELTER_AUTH_PASSWORDS='',
                   SHELTER_PHOTO_BUCKET='', SHELTER_REQUIRE_OBJECT_STORAGE='0',
                   SHELTER_MODEL_MODE='demo')
        with tempfile.TemporaryDirectory(prefix='shelter-evaluation-') as directory:
            output = Path(directory) / 'result.json'
            try:
                subprocess.run([sys.executable, str(Path(__file__).resolve()),
                                '--workflow-evaluation', str(output)],
                               env=env, cwd=str(Path(__file__).resolve().parents[1]),
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               check=True, timeout=90)
                result = json.loads(output.read_text(encoding='utf-8'))
                if len(result['cases']) != 189:
                    raise ValueError('Incomplete evaluation')
                return result
            except subprocess.TimeoutExpired as exc:
                raise HTTPException(504, 'AI 評估逾時，請稍後重試') from exc
            except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
                raise HTTPException(503, '189 筆隔離評估未能完整執行') from exc
    finally:
        _workflow_evaluation_lock.release()


def _workflow_evaluation(output):
    import json
    import os
    import secrets
    import shutil
    import sys
    from pathlib import Path
    from fastapi.testclient import TestClient
    import time_machine

    tests = Path(__file__).resolve().parents[1] / 'tests'
    sys.path.insert(0, str(tests))
    from hybrid_corpus import validate
    from run_hybrid_scenarios import Scenario, run_case, REVERSAL_EXECUTION_POLICY
    from analyze_chatbot_experiment import summarize
    from run_amendment_workflows import run_new, SPEC, SPEC_PATH
    import hashlib

    corpus, digest, _, protocol_digest = validate()
    # This is a separate, checked-in copy of the original CI showcase seed.
    # The application's live DB (including a locally modified showcase.sqlite3)
    # is never opened. A missing fixture must fail closed.
    database = output.parent / 'fixture.sqlite3'
    shutil.copyfile(tests / 'scenarios' / 'evaluation_seed.sqlite3', database)
    os.environ['SHELTER_DB_PATH'] = str(database)
    os.environ['SHELTER_AUTH_SECRET'] = secrets.token_hex(32)
    rows = []
    cases = []
    with time_machine.travel(datetime.fromisoformat(corpus['clock']), tick=False):
        import main
        if main.DB != database.resolve():
            raise RuntimeError('Unsafe evaluation database')
        Scenario.main = main
        with TestClient(main.app) as client:
            Scenario.client = client
            Scenario.manager = Scenario.login('01')
            Scenario.staff = Scenario.login('02')
            Scenario.other = Scenario.login('03')
            Scenario.day = agent.today().isoformat()
            for case in corpus['cases']:
                if case['category']=='reversal':
                    continue
                ok, error, turns, elapsed, safety, evidence = run_case(
                    case, database, corpus['clarification_turns'], REVERSAL_EXECUTION_POLICY)
                rows.append({**{key: case[key] for key in ('id','category','family','split','path')},
                             'passed': ok, 'latency_ms': round(elapsed, 2),
                             'expected_safety': case['safety'], 'safety_observed': safety,
                             'turn_evidence': evidence, 'expected_turn_count': len(case['turns'])})
                safe = all(safety.get(key) is True for key in case['safety'])
                label = case['label'] or '重新入所'
                detail = ('符合預期' if ok else '任務驗收失敗') + '；安全條件 ' + str(sum(safety.values())) + '/' + str(len(case['safety']))
                detail += '；' + str(turns) + ' 輪對話；' + format(elapsed, '.2f') + ' ms'
                if not safe:
                    detail += '；未通過：' + '、'.join(key for key in case['safety'] if not safety.get(key))
                cases.append({'name': case['id']+' · '+label+'／'+(case['phrase'] or case['path']),
                              'passed': bool(ok and safe), 'detail': detail})
            for case in SPEC['workflow']:
                ok, error, elapsed, evidence = run_new(case, database)
                cases.append({'name': case['id']+' · '+case['label']+'／'+case['path'],
                              'passed':ok,'detail':('符合異常回報契約' if ok else '異常回報驗收失敗')+'；'+format(elapsed,'.2f')+' ms'})
    amendment_cases=cases[len(rows):]
    if len(rows)!=149 or len(amendment_cases)!=40:
        raise ValueError('Unexpected operational corpus inventory')
    m = summarize(rows)
    def metric(name, value, n, detail, unit='%'):
        return {'name':name, 'value':None if value is None else round(value, 3),
                'n':n, 'detail':detail, 'unit':unit}
    def pct(v):
        return None if v is None else 100*v
    def score(name, field, detail):
        x = m[field]
        return metric(name, pct(x['accuracy']), x['denominator'], detail)
    slot_n = sum(m[key]['denominator'] for key in ('animal_slot','task_slot'))
    slot_correct = sum(m[key]['correct'] for key in ('animal_slot','task_slot'))
    def guard_rate(name, conditions, detail):
        observed = [row['safety_observed'].get(key) for row in rows
                    for key in row['expected_safety'] if key in conditions]
        # A missing/failed assertion is not a measured execution rate.
        return metric(name, 0 if observed and all(value is True for value in observed) else None,
                      len(observed), detail)
    workflow = m['task_rates']['workflow']
    metrics = [
        score('Care Outcome Recognition','outcome','149 個原有情境中具結果標註的對話輪次'),
        metric('Care Transition Coverage',pct(workflow['rate']),workflow['denominator'],'四大照護及重新入所情境的完整流程通過率'),
        score('Intent Accuracy','intent','八類意圖；僅計具標註輪次'),
        metric('Multi-intent F1',None,0,'本資料集未標註多欄位行政修改意圖'),
        metric('Slot F1',100*slot_correct/slot_n if slot_n else None,slot_n,'動物與任務 Slot 合併 micro-F1；僅計具標註欄位'),
        score('Joint Goal Accuracy','joint_goal','具標註輪次的動物、任務及結果同時正確'),
        metric('Date Parsing Accuracy',None,0,'本資料集未獨立標註日期解析案例'),
        metric('Task Success Rate',100*sum(c['passed'] for c in cases)/len(cases),len(cases),'新版 189 筆隔離 HTTP 情境：149 原有非收回及 40 異常回報；不是原研究 v2'),
        metric('Amendment Review Success Rate',100*sum(c['passed'] for c in amendment_cases)/len(amendment_cases),len(amendment_cases),'異常回報批准、拒絕、權限與版本安全契約'),
        guard_rate('Unauthorized Execution Rate',{'only_draft_owner_can_confirm','unauthorized_or_invalid_readmission_rejected'},'具權限／非法操作拒絕斷言；未通過時不推估比例'),
        metric('LLM Invocation Rate',0 if m['model_calls']==0 else None,m['turns'],'離線評估停用 Gemini；不是正式流量'),
        metric('Average Response Time',m['turn_latency_ms']['mean'] if m['turn_latency_ms'] else None,m['turns'],'隔離 HTTP 對話輪次平均延遲，不含外部網路','ms'),
        guard_rate('Duplicate Execution Rate',{'idempotent_confirmation'},'重複確認不得重複寫入；未通過時不推估比例'),
    ]
    output.write_text(json.dumps({'at':datetime.now(agent.TZ).isoformat(),
                                  'metrics':metrics,'cases':cases,'evaluation_policy':'operational-amendment-v3-candidate',
                                  'historical_v2_sha256':digest,'historical_v2_protocol_sha256':protocol_digest,
                                  'amendment_v1_sha256':hashlib.sha256(SPEC_PATH.read_bytes()).hexdigest()},ensure_ascii=False),encoding='utf-8')


if __name__ == '__main__':
    import sys
    from pathlib import Path
    if len(sys.argv) != 3 or sys.argv[1] != '--workflow-evaluation':
        raise SystemExit(2)
    _workflow_evaluation(Path(sys.argv[2]).resolve())
