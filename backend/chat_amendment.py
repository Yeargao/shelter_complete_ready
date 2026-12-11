"""Bounded offline amendment collection. Resolution is read-only and owner-scoped.

No model, free-form database identifier, or inferred physical fact is used.
Every collected request still requires an explicit, session-bound confirmation.
"""
from datetime import date,timedelta
import re
import care_workflow as care
import care_dialogue as dialogue
import report_amendment as amendment
import stay_scope

_UNSAFE=re.compile(r'[?？]|如果|假如|假設|可能|不確定|不知道|好像|不要|不用|別送|取消|如何|怎麼|能不能|是否')
_REQUEST=re.compile(r'異常回報|(?:更正|修改|修正).{0,32}回報|回報(?:填|寫|報|按)?錯(?:了)?')
_RESULT=re.compile(r'(?:回報)?(?:結果\s*[:：是為]?|改成|改為|應該是|應為|正確是)\s*')
_REASON=re.compile(r'(?:[,，]\s*)?(?:原因\s*[:：是為]?|因為)\s*')
_NOTE=re.compile(r'(?:[,，]\s*)?備註\s*[:：]\s*')
_DATE_SLOT=re.compile(r'(?:[,，]\s*)?(?:更正日期|實際施打日期|實際驅蟲日期|實際日期|希望更正的日期)\s*[:：]\s*')
_EVIDENCE=re.compile(r'(?:[,，]\s*)?(?:佐證|證據參照|證據)\s*[:：]\s*')
_SLOTS=re.compile('|'.join('(?P<'+key+'>'+pattern.pattern+')' for key,pattern in
    (('clinical_date',_DATE_SLOT),('evidence',_EVIDENCE),('note',_NOTE),('reason',_REASON),('result',_RESULT))))
_DATE=re.compile(r'今天|昨日|昨天|前天|\d{4}-\d{2}-\d{2}')
# A conversational result reply is scoped to an already selected report.
_CONTEXT_RESULT=re.compile(r'^(?:牠|它)?(?:其實|實際上|真正的結果)(?:是|為)\s*(.+?)(?:的)?[。！!]*$')

def contextual_result(q, previous):
    if not previous or not previous.get('task_id') or _UNSAFE.search(q):
        return None
    m=_CONTEXT_RESULT.fullmatch(q.strip())
    return m[1].strip() if m else None

# Legacy generated IDs contain a literal Chinese task label and may have
# a dated suffix. Exact ownership and report version are still checked in DB.
_GENERATED_ID=r'(?:[A-Za-z0-9_-]+:)*[0-9]+:[\u3400-\u9fff]+(?:@\d{4}-\d{2}-\d{2})?'
_ID=re.compile(r'(?<![A-Za-z0-9_:@-])(?:'+_GENERATED_ID+r'|[A-Za-z0-9_:@-]{6,160})(?![A-Za-z0-9_:@-])')
_CANONICAL_ID=r'(?:'+_GENERATED_ID+r'|[A-Za-z0-9_:@-]{1,160})'


def _staff(db,uid):
    row=db.execute('SELECT staff_id FROM weekly_staff_accounts WHERE user_id=?',(uid,)).fetchone()
    if not row: raise ValueError('找不到員工帳號')
    return row[0]


def _slot_text(text):
    return text.strip().strip(' ,，。！!')


def _parts(q):
    markers=list(_SLOTS.finditer(q))
    slots={}
    for i,m in enumerate(markers):
        key=m.lastgroup
        if key in slots:raise ValueError('更正欄位重複，請逐項核對')
        slots[key]=_slot_text(q[m.end():markers[i+1].start() if i+1<len(markers) else len(q)])
    return _slot_text(q[:markers[0].start()] if markers else q),slots


def _clinical_date(value,today):
    if value in ('今天','昨天','昨日','前天'):
        return (today-timedelta(days={'今天':0,'昨天':1,'昨日':1,'前天':2}[value])).isoformat()
    try:
        d=date.fromisoformat(value)
        if d.isoformat()!=value or d>today:raise ValueError()
    except (TypeError,ValueError):
        raise ValueError('更正日期須為 YYYY-MM-DD 或明確相對日期，不可晚於今日') from None
    return d.isoformat()


def parse_canonical(q):
    """One parser for the exact preview and confirmation; no hidden slots."""
    head,slots=_parts(q)
    m=re.fullmatch(r'(確認送出)?異常回報\s+(?:任務\s*)?('+_CANONICAL_ID+r')',head)
    if not m or len(m[2])>160 or not slots.get('result') or not slots.get('reason'):return None
    return bool(m[1]),m[2],slots


_STATUS={'pending':'待審核','awaiting_impact':'待影響確認','amended':'已批准','rejected':'未通過'}


def query_requests(db,uid,q):
    """Read-only status filter over the caller's already scoped requests."""
    if not re.match(r'^(?:查詢|查看|列出|查一下)',q):return None
    if re.search(r'影響|[a-f0-9]{32}',q):return None
    m=re.fullmatch(r'(?:查詢|查看|列出|查一下)\s*(.*?)異常回報(?:申請)?(?:狀態|進度|紀錄)?[。?？]*',q)
    if not m:return None
    subject=m[1].strip()
    if subject not in ('我的','所有','全部'):subject=subject.removesuffix('的').strip()
    rows=amendment.list_requests(db,uid,uid==1)
    if subject not in ('','我的','所有','全部'):
        ids=re.fullmatch(r'#\s*(\d+)',subject)
        rows=[x for x in rows if (str(x['animal_id'])==ids[1] if ids else
            (x.get('animal_name') or '').casefold()==subject.casefold())]
    return '異常回報：'+str(len(rows))+' 筆'+''.join(
        '\n'+(x.get('animal_name') or str(x['animal_id']))+'｜'+care.display_label(x.get('label') or x['task_id'])+
        '｜'+_STATUS.get(x['status'],x['status'])+'｜'+x['request_id'] for x in rows[:50])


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
    if re.search(_GENERATED_ID,subject) or re.search(r'任務\s*[A-Za-z0-9_:@-]{6,}',subject):return []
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
    if state.get('clinical_date'):text+=' 更正日期：'+state['clinical_date']
    if state.get('evidence'):text+=' 佐證：'+state['evidence']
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
    bare_reason=bool(previous and previous.get('task_id') and previous.get('result') and not previous.get('reason') and not explicit and re.fullmatch(r'(?:(?:原先|原本|之前|剛剛|剛才|當時|昨天|前次|不小心|手滑|操作時|登記時|我|是|的)\s*)*(?:誤按|按錯(?:了)?|選錯(?:了)?|填錯(?:了)?|登記錯(?:了)?|誤植|輸入錯(?:了)?)[。！!]*',q.strip()))
    natural_result=contextual_result(q,previous) if not explicit else None
    if not explicit and not bare_reason and natural_result is None and not re.match(r'^(?:第?\s*\d{1,2}(?:項|個)?$|(?:回報)?結果\s*[:：是為]|改成|改為|原因\s*[:：是為]|因為|備註\s*[:：]|(?:更正日期|實際施打日期|實際驅蟲日期|實際日期|希望更正的日期|佐證|證據參照|證據)\s*[:：])',q):
        return None
    staff=_staff(db,uid)
    if explicit:
        subject,slots=_parts(q)
        rows=_resolve(db,staff,subject,today,active)
        if not rows:return {'message':'找不到符合條件的本人已完成回報，請提供動物名稱、任務或回報日期。'}
        if len(rows)>1:
            opts=[amendment.options(db,r['task_id'],staff) for r in rows[:12]]
            versions=[_version(x) for x in opts]
            choices=[{'label':str(i+1)+' '+r['name']+' · '+care.display_label(r['label'])+' · '+r['reported_at'][:10],
                      'question':str(i+1)} for i,r in enumerate(rows[:12])]
            return {'message':'找到多項本人已完成回報，請指定一項；尚未送出。','suggestions':choices,
                    'state':{'candidates':versions,**slots},'slot':'amendment_target'}
        opt=amendment.options(db,rows[0]['task_id'],staff)
        if previous and previous.get('task_id')==opt['task_id'] and _version(opt)!={k:previous[k] for k in _version(opt)}:
            return {'message':'原回報版本已變動，請重新選擇。'}
        state={**_version(opt),**slots}
    else:
        state=dict(previous)
        selected=re.fullmatch(r'第?\s*(\d{1,2})(?:項|個)?',q)
        if selected and state.get('candidates'):
            index=int(selected[1])-1
            if not 0<=index<len(state['candidates']):return {'message':'選項無效，請重新選擇。','state':state}
            version=state['candidates'][index]
            opt=amendment.options(db,version['task_id'],staff)
            if _version(opt)!=version:return {'message':'原回報版本已變動，請重新選擇。'}
            state={**_version(opt),**{k:v for k,v in state.items() if k in ('result','reason','note','clinical_date','evidence')}}
        elif state.get('task_id'):
            opt=amendment.options(db,state['task_id'],staff)
            if _version(opt)!={k:state[k] for k in _version(opt)}:return {'message':'原回報版本已變動，請重新選擇。'}
            if selected and state.get('result') and not state.get('reason'):
                return {'message':'目前沒有編號選項，請直接輸入更正原因。尚未送出。','state':state,'slot':'amendment_reason'}
            _,slots=_parts(q)
            if natural_result is not None:
                candidate=care.result_code(opt['label'],natural_result)
                if not candidate:
                    # Reuse the whole-utterance grammar for the already selected task.
                    pairs=dialogue.choices(natural_result,[opt['label']])
                    if len(pairs)==1:
                        candidate=pairs[0][1]
                if not candidate or candidate not in care.allowed(opt['label']):
                    return {'message':'無法確認唯一的更正結果，請選擇適用結果。尚未送出。','state':state,
                            'suggestions':[{'label':x['title'],'question':'結果：'+x['code']} for x in opt['choices']],
                            'slot':'amendment_result'}
                slots={'result':candidate}
            if bare_reason:slots['reason']=q.strip().rstrip('。！!')
            state.update(slots)
        else:return {'message':'請先選擇要更正的本人回報。','state':state}
    if 'clinical_date' in state:
        state['clinical_date']=_clinical_date(state['clinical_date'],today)
        if opt['label'] not in ('確認疫苗紀錄','疫苗施打','更新疫苗紀錄','基礎驅蟲'):
            return {'message':'此任務沒有可更正的醫療日期，請重新選擇。'}
        if not state.get('result'):state['result']=opt['original_result']
    code=care.result_code(opt['label'],state['result']) if state.get('result') else None
    if not code and state.get('result') in care.allowed(opt['label']):code=state['result']
    if not code:
        suggestions=[{'label':x['title'],'question':'結果：'+x['code']} for x in opt['choices']]
        return {'message':'請選擇更正後的結果：'+care.display_label(opt['label'])+'；目前有效回報 '+care.result_title(opt['label'],opt['original_result'])+'。','state':state,'suggestions':suggestions,'semantic_outcome':bool(state.get('result')),'slot':'amendment_result'}
    state['result']=code
    if not state.get('reason'):
        return {'message':'請直接輸入更正原因，例如「原先誤按」，也可使用「原因：原先誤按」。尚未送出。','state':state,'slot':'amendment_reason'}
    if opt['label'] in ('疫苗施打','基礎驅蟲') and opt['original_result']=='failed' and code=='done' and not state.get('clinical_date'):
        return {'message':'請提供實際醫療更正日期，例如「更正日期：2026-11-23」。尚未送出。','state':state,'slot':'amendment_date'}
    if state.get('clinical_date') and not state.get('evidence'):
        return {'message':'請提供醫療更正佐證，例如「佐證：原始醫療紀錄編號」。尚未送出。','state':state,'slot':'amendment_evidence'}
    return {'canonical':_canonical(state)}
