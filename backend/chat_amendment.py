"""Bounded offline amendment collection. Resolution is read-only and owner-scoped.

No model, free-form database identifier, or inferred physical fact is used.
Every collected request still requires an explicit, session-bound confirmation.
"""
from datetime import date,timedelta
import re
import care_workflow as care
import report_amendment as amendment
import stay_scope

_UNSAFE=re.compile(r'[?？]|如果|假如|假設|可能|不確定|不知道|好像|不要|不用|別送|取消|如何|怎麼|能不能|是否')
_REQUEST=re.compile(r'異常回報|(?:更正|修改|修正).{0,32}回報|回報(?:填|寫|報|按)?錯(?:了)?')
_RESULT=re.compile(r'(?:回報)?(?:結果\s*[:：是為]?|改成|改為|應該是|應為|正確是)\s*')
_REASON=re.compile(r'(?:[,，]\s*)?(?:原因\s*[:：是為]?|因為)\s*')
_NOTE=re.compile(r'(?:[,，]\s*)?備註\s*[:：]\s*')
_DATE=re.compile(r'今天|昨日|昨天|前天|\d{4}-\d{2}-\d{2}')
_ID=re.compile(r'(?<![A-Za-z0-9_:-])[A-Za-z0-9_:-]{6,160}(?![A-Za-z0-9_:-])')


def _staff(db,uid):
    row=db.execute('SELECT staff_id FROM weekly_staff_accounts WHERE user_id=?',(uid,)).fetchone()
    if not row: raise ValueError('找不到員工帳號')
    return row[0]


def _slot_text(text):
    return text.strip().strip(' ,，。！!')


def _parts(q):
    note=None;reason=None;result=None
    m=_NOTE.search(q)
    if m:note=_slot_text(q[m.end():]);q=q[:m.start()]
    m=_REASON.search(q)
    if m:reason=_slot_text(q[m.end():]);q=q[:m.start()]
    m=_RESULT.search(q)
    if m:result=_slot_text(q[m.end():]);q=q[:m.start()]
    return _slot_text(q),result,reason,note


def _version(opt):
    return {'task_id':opt['task_id'],'report_id':opt['report_id'],'base_version_id':opt['base_version_id']}


def _owned(db,staff):
    return [dict(r) for r in db.execute("""SELECT t.task_id,t.label,t.animal_id,a.name,i.report_id,i.reported_at
        FROM weekly_reports w JOIN weekly_tasks t ON t.task_id=w.task_id
        JOIN animals a ON a.id=t.animal_id JOIN weekly_report_instances i ON i.task_id=t.task_id
        WHERE w.staff_id=? AND t.state='done' AND i.status='active'
        ORDER BY i.reported_at DESC,t.task_id""",(staff,))
        if stay_scope.for_report(db,r['report_id']) and stay_scope.for_report(db,r['report_id'])==stay_scope.current(db,r['animal_id'])]


def _resolve(db,staff,subject,today,active):
    rows=_owned(db,staff)
    # A literal complete identifier must match an owned row, never fall back
    # to a similarly named animal or a guessed ID.
    explicit={x for x in _ID.findall(subject) if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',x)}
    exact=[r for r in rows if r['task_id'] in explicit]
    if exact:return exact
    if re.search(r'任務\s*[A-Za-z0-9_:-]{6,}',subject):return []
    labels={label for label in care.RULES if label in subject or care.display_label(label) in subject}
    if not labels and ('健康回報' in subject or '健康狀況' in subject or '健康狀態' in subject):
        labels={'健康狀態待確認'}
    if labels:rows=[r for r in rows if r['label'] in labels]
    days=_DATE.findall(subject)
    if len(set(days))>1:raise ValueError('請指定單一回報日期')
    if days:
        day=days[0]
        if day in ('今天','昨天','昨日','前天'):
            day=(today-timedelta(days={'今天':0,'昨天':1,'昨日':1,'前天':2}[day])).isoformat()
        else:day=date.fromisoformat(day).isoformat()
        rows=[r for r in rows if r['reported_at'][:10]==day]
    ids=re.findall(r'#\s*(\d+)',subject)
    if ids:rows=[r for r in rows if str(r['animal_id']) in ids]
    # Restrict by a known name even when multiple animals have that name.
    named=[r for r in rows if r['name'] and r['name'].casefold() in subject.casefold()]
    if named:return named
    if ids:return rows
    if re.search(r'這隻|那隻|牠|它|剛才的動物',subject):
        return [r for r in rows if r['animal_id']==active] if active else []
    # Strip only vocabulary for the amendment itself; an unknown name is
    # never silently replaced with the user's sole completed task.
    rest=subject
    for word in sorted({*care.RULES,*(care.display_label(l) for l in care.RULES),'健康回報','健康狀況','健康狀態'},key=len,reverse=True):
        rest=rest.replace(word,'')
    rest=_DATE.sub('',rest)
    rest=re.sub(r'異常回報|回報(?:填|寫|報|按)?錯(?:了)?|更正|修改|修正|回報|任務|我想|我要|我|請幫我|請|幫我|麻煩|剛才|之前|的|一下|要|想|[ ,，。！!]','',rest)
    if rest.strip():return []
    return rows


def _canonical(state):
    text='異常回報 '+state['task_id']+' 結果：'+state['result']+' 原因：'+state['reason']
    if state.get('note') is not None:text+=' 備註：'+state['note']
    return text


def collect(db,uid,q,active,today,previous=None):
    """Return canonical request or a version-bound collection question.

    None means this turn is unrelated and should follow the normal router.
    """
    explicit=bool(_REQUEST.search(q))
    if not explicit and not previous:return None
    if _UNSAFE.search(q) or (q.startswith('確認送出') or re.match(r'^(?:查詢|查看|列出|預覽)',q)):
        return None
    if not explicit and not re.match(r'^(?:第?\s*\d{1,2}(?:項|個)?$|(?:回報)?結果\s*[:：是為]|改成|改為|原因\s*[:：是為]|因為|備註\s*[:：])',q):
        return None
    staff=_staff(db,uid)
    if explicit:
        subject,result,reason,note=_parts(q)
        rows=_resolve(db,staff,subject,today,active)
        if not rows:return {'message':'找不到符合條件的本人已完成回報，請提供動物名稱、任務或回報日期。'}
        if len(rows)>1:
            opts=[amendment.options(db,r['task_id'],staff) for r in rows[:12]]
            versions=[_version(x) for x in opts]
            choices=[{'label':str(i+1)+' '+r['name']+' · '+care.display_label(r['label'])+' · '+r['reported_at'][:10],
                      'question':str(i+1)} for i,r in enumerate(rows[:12])]
            return {'message':'找到多項本人已完成回報，請指定一項；尚未送出。','suggestions':choices,
                    'state':{'candidates':versions,'result':result,'reason':reason,'note':note}}
        opt=amendment.options(db,rows[0]['task_id'],staff)
        if previous and previous.get('task_id')==opt['task_id'] and _version(opt)!={k:previous[k] for k in _version(opt)}:
            return {'message':'原回報版本已變動，請重新選擇。'}
        state={**_version(opt),'result':result,'reason':reason,'note':note}
    else:
        state=dict(previous)
        selected=re.fullmatch(r'第?\s*(\d{1,2})(?:項|個)?',q)
        if selected and state.get('candidates'):
            index=int(selected[1])-1
            if not 0<=index<len(state['candidates']):return {'message':'選項無效，請重新選擇。','state':state}
            version=state['candidates'][index]
            opt=amendment.options(db,version['task_id'],staff)
            if _version(opt)!=version:return {'message':'原回報版本已變動，請重新選擇。'}
            state={**_version(opt),'result':state.get('result'),'reason':state.get('reason'),'note':state.get('note')}
        elif state.get('task_id'):
            opt=amendment.options(db,state['task_id'],staff)
            if _version(opt)!={k:state[k] for k in _version(opt)}:return {'message':'原回報版本已變動，請重新選擇。'}
            _,result,reason,note=_parts(q)
            for key,value in (('result',result),('reason',reason),('note',note)):
                if value is not None:state[key]=value
        else:return {'message':'請先選擇要更正的本人回報。','state':state}
    code=care.result_code(opt['label'],state['result']) if state.get('result') else None
    if not code and state.get('result') in care.allowed(opt['label']):code=state['result']
    if not code:
        suggestions=[{'label':x['title'],'question':'結果：'+x['code']} for x in opt['choices']]
        return {'message':'請選擇更正後的結果：'+care.display_label(opt['label'])+'；目前有效回報 '+care.result_title(opt['label'],opt['original_result'])+'。','state':state,'suggestions':suggestions}
    state['result']=code
    if not state.get('reason'):
        return {'message':'請輸入更正原因，例如「原因：原先誤按」。尚未送出。','state':state}
    return {'canonical':_canonical(state)}
