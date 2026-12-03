"""Bounded local natural-language scheduling and current workflow knowledge.

No database writes, user-supplied executable code, external retrieval or model calls
in the parser/retriever. The caller owns authorization and the existing solver.
"""
from datetime import date, timedelta
import re
import hashlib
import json
import care_workflow as care
import chat_workflows as guidance

SCHEDULE_PREFIX=re.compile(r'^(?:請\s*)?(?:幫我\s*重新排程|預覽\s*(?:重新排程|動態排程)|依照已登錄(?:的)?班表變動\s*重新排程|依照上次套用後已登錄(?:的)?|幫我\s*從(?:今天|明天|後天|[0-9]{4}-[0-9]{2}-[0-9]{2})開始重新排程)')
SCHEDULE_SYNTAX=re.compile(r'^(?:請\s*)?(?:幫我\s*重新排程|預覽\s*(?:重新排程|動態排程)|依照已登錄(?:的)?班表變動\s*重新排程)\s*(今天|明天|後天|\d{4}-\d{2}-\d{2})?\s*(局部|全域)?\s*([,，]?[ \t]*(?:緊急任務優先|優先安排緊急任務|緊急優先|工時優先))?[。！!]?$',re.ASCII)
START_SYNTAX=re.compile(r'^(?:請\s*)?幫我\s*從(今天|明天|後天|\d{4}-\d{2}-\d{2})開始重新排程\s*(局部|全域)?\s*([,，]?[ \t]*(?:緊急任務優先|優先安排緊急任務|緊急優先|工時優先))?[。！!]?$',re.ASCII)
SCHEDULE_EVENT_LABELS={'請假':'leave','班表更新':'shift','新緊急任務':'urgent_task'}
EVENT_SYNTAX=re.compile(r'^(?:請\s*)?依照上次套用後已登錄(?:的)?((?:請假|班表更新|新緊急任務)(?:(?:與|及|和)(?:請假|班表更新|新緊急任務)){0,2})\s*重新排程\s*(今天|明天|後天|\d{4}-\d{2}-\d{2})?\s*(局部|全域)?\s*([,，]?[ \t]*(?:緊急任務優先|優先安排緊急任務|緊急優先|工時優先))?[。！!]?(r'^(?:收容所)?知識庫(?:\s*[:：]\s*|\s+|$)')


def schedule_options(question,current):
    """Explicit request only; all unsupported modifiers fail closed."""
    if not SCHEDULE_PREFIX.match(question):
        return None
    event_match=EVENT_SYNTAX.fullmatch(question)
    required_events=()
    if event_match:
        labels,when,scope,priority=event_match.groups()
        required_events=tuple(SCHEDULE_EVENT_LABELS[label] for label in re.split(r'與|及|和',labels))
        if len(required_events)!=len(set(required_events)):
            raise ValueError('事件種類不可重複；請明確指定已登錄的事件。')
    else:
        match=SCHEDULE_SYNTAX.fullmatch(question) or START_SYNTAX.fullmatch(question)
        if not match:
            raise ValueError('請使用「預覽重新排程 明天 局部」或「依照上次套用後已登錄的請假與新緊急任務重新排程 今天 局部 緊急優先」。不會自行修改班表或套用排程。')
        when,scope,priority=match.groups()
    try:
        relative_days={None:0,'今天':0,'明天':1,'後天':2}
        day=current+timedelta(days=relative_days[when]) if when in relative_days else date.fromisoformat(when)
    except (ValueError,OverflowError):
        raise ValueError('排程日期無效，請輸入 YYYY-MM-DD。') from None
    if not 0<=(day-current).days<=30:
        raise ValueError('請指定今天至未來30日內的起始日；每次預覽七天。')
    options={'week':day,'rolling':True,'strategy':'global' if scope=='全域' else 'local',
             'priority_policy':'urgent_first' if priority and '緊急' in priority else 'coverage_first',
             'solver_budget_seconds':6.0}
    if required_events:
        options['required_events']=required_events
    return options


def knowledge_receipt(hit):
    """Fingerprint the actual returned knowledge passage, not the user's text."""
    if not hit['sources']:
        return {'status':hit.get('status','not_found'),'source_count':0,'content_sha256':None}
    content=json.dumps({'sources':hit['sources'],'lines':hit['lines']},ensure_ascii=False,sort_keys=True,separators=(',',':'))
    return {'status':'found','source_count':len(hit['sources']),
            'content_sha256':hashlib.sha256(content.encode()).hexdigest()}


def knowledge_lookup(question,role):
    """Retrieve bounded current runtime guidance; no historical docs or private records."""
    prefix=KNOWLEDGE_PREFIX.match(question)
    if not prefix:
        return None
    if role not in ('manager','caregiver'):
        return {'lines':['此角色無權查閱收容所知識庫。'],'sources':[],'topic':None,'status':'denied'}
    query=question[prefix.end():].strip().rstrip('。？?').strip()
    # Match exact, known topics and aliases, never interpret the remainder as an action.
    aliases={'健康':'健康照護','健康流程':'健康照護','健康照護流程':'健康照護',
             '疫苗流程':'疫苗','驅蟲流程':'驅蟲','絕育流程':'絕育',
             '如何回報':'回報','回報流程':'回報','如何指派':'排程','派工':'排程',
             '重新入所流程':'重新入所','回報錯了怎麼辦':'異常回報','如何更正回報':'異常回報',
             '異常回報流程':'異常回報','員工請假怎麼辦':'請假','請假後如何調整排程':'請假',
             '緊急異常':'緊急處理','動物突然受傷怎麼辦':'緊急處理'}
    query=aliases.get(query,query)
    if query in care.GROUPS:
        return {'lines':care.workflow_lines(query),'sources':['backend/care_workflow.py::workflow_lines / '+query],
                'topic':query}
    # Specific result questions use the same transition authority, including
    # source-dependent branches. Never treat the hypothetical result as a report.
    for label in care.RULES:
        public=care.display_label(label)
        for code,title,_ in care.RULES[label]:
            if query in (f'{public}{title}的下一步',f'{public} {title} 下一步',f'{public}{title}後怎麼辦'):
                return {'lines':[f'{public} →（{title}）→ {care.describe_next(label,code)}',
                                 '這是條件式流程，不代表已完成任何回報。'],
                        'sources':['backend/care_workflow.py::describe_next / '+label+' / '+code],'topic':public}
        if query in (label,care.display_label(label),care.display_label(label)+'流程'):
            return {'lines':guidance.care_task_steps(label),
                    'sources':['backend/chat_workflows.py::care_task_steps / '+label,
                               'backend/care_workflow.py::RULES / '+label],'topic':care.display_label(label)}
    policies={'回報':(guidance.STAFF_STEPS,'backend/chat_workflows.py::STAFF_STEPS',('manager','caregiver')),
              '排程':(guidance.ASSIGN_STEPS,'backend/chat_workflows.py::ASSIGN_STEPS',('manager',)),
              '重新入所':(guidance.READMIT_STEPS,'backend/chat_workflows.py::READMIT_STEPS',('manager',)),
              '緊急處理':(guidance.EMERGENCY_GUIDE,'backend/chat_workflows.py::EMERGENCY_GUIDE',('manager','caregiver')),
              '異常回報':('\n'.join(guidance.AMENDMENT_GUIDE if role=='manager' else guidance.AMENDMENT_GUIDE[:2]),
                         'backend/chat_workflows.py::AMENDMENT_GUIDE',('manager','caregiver')),
              '請假':(guidance.LEAVE_GUIDE if role=='manager' else guidance.STAFF_LEAVE_GUIDE,
                     'backend/chat_workflows.py::'+('LEAVE_GUIDE' if role=='manager' else 'STAFF_LEAVE_GUIDE'),('manager','caregiver'))}
    if query in policies:
        content,source,roles=policies[query]
        if role in roles:
            return {'lines':[content],'sources':[source],'topic':query}
        return {'lines':['此項管理者操作不在你的權限內，請聯絡管理者。'],'sources':[],'topic':None,'status':'denied'}
    topics=['健康照護','疫苗','驅蟲','絕育','回報','傷病治療','更新疫苗紀錄','異常回報','請假','緊急處理']
    if role=='manager':
        topics+=['排程','重新入所']
    return {'lines':['目前知識庫沒有可核對的對應條目。可查詢：'+'、'.join(topics)+'。不提供診斷、用藥或個別動物事實。'],
            'sources':[],'topic':None}
,re.ASCII)
KNOWLEDGE_PREFIX=re.compile(r'^(?:收容所)?知識庫(?:\s*[:：]\s*|\s+|$)')


def schedule_options(question,current):
    """Explicit request only; all unsupported modifiers fail closed."""
    if not SCHEDULE_PREFIX.match(question):
        return None
    match=SCHEDULE_SYNTAX.fullmatch(question) or START_SYNTAX.fullmatch(question)
    if not match:
        raise ValueError('請使用「預覽重新排程 明天 局部」或「預覽重新排程 2026-12-10 全域 緊急優先」。不會自行修改班表或套用排程。')
    when,scope,priority=match.groups()
    try:
        relative_days={None:0,'今天':0,'明天':1,'後天':2}
        day=current+timedelta(days=relative_days[when]) if when in relative_days else date.fromisoformat(when)
    except (ValueError,OverflowError):
        raise ValueError('排程日期無效，請輸入 YYYY-MM-DD。') from None
    if not 0<=(day-current).days<=30:
        raise ValueError('請指定今天至未來30日內的起始日；每次預覽七天。')
    return {'week':day,'rolling':True,'strategy':'global' if scope=='全域' else 'local',
            'priority_policy':'urgent_first' if priority and '緊急' in priority else 'coverage_first',
            'solver_budget_seconds':6.0}


def knowledge_receipt(hit):
    """Fingerprint the actual returned knowledge passage, not the user's text."""
    if not hit['sources']:
        return {'status':hit.get('status','not_found'),'source_count':0,'content_sha256':None}
    content=json.dumps({'sources':hit['sources'],'lines':hit['lines']},ensure_ascii=False,sort_keys=True,separators=(',',':'))
    return {'status':'found','source_count':len(hit['sources']),
            'content_sha256':hashlib.sha256(content.encode()).hexdigest()}


def knowledge_lookup(question,role):
    """Retrieve bounded current runtime guidance; no historical docs or private records."""
    prefix=KNOWLEDGE_PREFIX.match(question)
    if not prefix:
        return None
    if role not in ('manager','caregiver'):
        return {'lines':['此角色無權查閱收容所知識庫。'],'sources':[],'topic':None,'status':'denied'}
    query=question[prefix.end():].strip().rstrip('。？?').strip()
    # Match exact, known topics and aliases, never interpret the remainder as an action.
    aliases={'健康':'健康照護','健康流程':'健康照護','健康照護流程':'健康照護',
             '疫苗流程':'疫苗','驅蟲流程':'驅蟲','絕育流程':'絕育',
             '如何回報':'回報','回報流程':'回報','如何指派':'排程','派工':'排程',
             '重新入所流程':'重新入所','回報錯了怎麼辦':'異常回報','如何更正回報':'異常回報',
             '異常回報流程':'異常回報','員工請假怎麼辦':'請假','請假後如何調整排程':'請假',
             '緊急異常':'緊急處理','動物突然受傷怎麼辦':'緊急處理'}
    query=aliases.get(query,query)
    if query in care.GROUPS:
        return {'lines':care.workflow_lines(query),'sources':['backend/care_workflow.py::workflow_lines / '+query],
                'topic':query}
    # Specific result questions use the same transition authority, including
    # source-dependent branches. Never treat the hypothetical result as a report.
    for label in care.RULES:
        public=care.display_label(label)
        for code,title,_ in care.RULES[label]:
            if query in (f'{public}{title}的下一步',f'{public} {title} 下一步',f'{public}{title}後怎麼辦'):
                return {'lines':[f'{public} →（{title}）→ {care.describe_next(label,code)}',
                                 '這是條件式流程，不代表已完成任何回報。'],
                        'sources':['backend/care_workflow.py::describe_next / '+label+' / '+code],'topic':public}
        if query in (label,care.display_label(label),care.display_label(label)+'流程'):
            return {'lines':guidance.care_task_steps(label),
                    'sources':['backend/chat_workflows.py::care_task_steps / '+label,
                               'backend/care_workflow.py::RULES / '+label],'topic':care.display_label(label)}
    policies={'回報':(guidance.STAFF_STEPS,'backend/chat_workflows.py::STAFF_STEPS',('manager','caregiver')),
              '排程':(guidance.ASSIGN_STEPS,'backend/chat_workflows.py::ASSIGN_STEPS',('manager',)),
              '重新入所':(guidance.READMIT_STEPS,'backend/chat_workflows.py::READMIT_STEPS',('manager',)),
              '緊急處理':(guidance.EMERGENCY_GUIDE,'backend/chat_workflows.py::EMERGENCY_GUIDE',('manager','caregiver')),
              '異常回報':('\n'.join(guidance.AMENDMENT_GUIDE if role=='manager' else guidance.AMENDMENT_GUIDE[:2]),
                         'backend/chat_workflows.py::AMENDMENT_GUIDE',('manager','caregiver')),
              '請假':(guidance.LEAVE_GUIDE if role=='manager' else guidance.STAFF_LEAVE_GUIDE,
                     'backend/chat_workflows.py::'+('LEAVE_GUIDE' if role=='manager' else 'STAFF_LEAVE_GUIDE'),('manager','caregiver'))}
    if query in policies:
        content,source,roles=policies[query]
        if role in roles:
            return {'lines':[content],'sources':[source],'topic':query}
        return {'lines':['此項管理者操作不在你的權限內，請聯絡管理者。'],'sources':[],'topic':None,'status':'denied'}
    topics=['健康照護','疫苗','驅蟲','絕育','回報','傷病治療','更新疫苗紀錄','異常回報','請假','緊急處理']
    if role=='manager':
        topics+=['排程','重新入所']
    return {'lines':['目前知識庫沒有可核對的對應條目。可查詢：'+'、'.join(topics)+'。不提供診斷、用藥或個別動物事實。'],
            'sources':[],'topic':None}
