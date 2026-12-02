"""Bounded local natural-language scheduling and current workflow knowledge.

No database writes, user-supplied executable code, external retrieval or model calls
in the parser/retriever. The caller owns authorization and the existing solver.
"""
from datetime import date, timedelta
import re
import care_workflow as care
import chat_workflows as guidance

SCHEDULE_PREFIX=re.compile(r'^(?:請\s*)?(?:幫我\s*重新排程|預覽\s*(?:重新排程|動態排程))')
SCHEDULE_SYNTAX=re.compile(r'^(?:請\s*)?(?:幫我\s*重新排程|預覽\s*(?:重新排程|動態排程))\s*(今天|明天|\d{4}-\d{2}-\d{2})?\s*(局部|全域)?\s*(緊急優先|工時優先)?[。！!]?$',re.ASCII)
KNOWLEDGE_PREFIX=re.compile(r'^(?:收容所)?知識庫(?:\s*[:：]\s*|\s+|$)')


def schedule_options(question,current):
    """Explicit request only; all unsupported modifiers fail closed."""
    if not SCHEDULE_PREFIX.match(question):
        return None
    match=SCHEDULE_SYNTAX.fullmatch(question)
    if not match:
        raise ValueError('請使用「預覽重新排程 明天 局部」或「預覽重新排程 2026-12-10 全域 緊急優先」。不會自行修改班表或套用排程。')
    when,scope,priority=match.groups()
    try:
        day=current if when in (None,'今天') else current+timedelta(days=1) if when=='明天' else date.fromisoformat(when)
    except (ValueError,OverflowError):
        raise ValueError('排程日期無效，請輸入 YYYY-MM-DD。') from None
    if not 0<=(day-current).days<=30:
        raise ValueError('請指定今天至未來30日內的起始日；每次預覽七天。')
    return {'week':day,'rolling':True,'strategy':'global' if scope=='全域' else 'local',
            'priority_policy':'urgent_first' if priority=='緊急優先' else 'coverage_first',
            'solver_budget_seconds':6.0}


def knowledge_lookup(question,role):
    """Retrieve bounded current runtime guidance; no historical docs or private records."""
    prefix=KNOWLEDGE_PREFIX.match(question)
    if not prefix:
        return None
    query=question[prefix.end():].strip().rstrip('。？?').strip()
    # Match exact, known topics and aliases, never interpret the remainder as an action.
    aliases={'健康':'健康照護','健康流程':'健康照護','健康照護流程':'健康照護',
             '疫苗流程':'疫苗','驅蟲流程':'驅蟲','絕育流程':'絕育',
             '如何回報':'回報','回報流程':'回報','如何指派':'排程','派工':'排程',
             '重新入所流程':'重新入所'}
    query=aliases.get(query,query)
    if query in care.GROUPS:
        return {'lines':care.workflow_lines(query),'sources':['backend/care_workflow.py::workflow_lines / '+query],
                'topic':query}
    for label in care.RULES:
        if query in (label,care.display_label(label),care.display_label(label)+'流程'):
            return {'lines':guidance.care_task_steps(label),
                    'sources':['backend/chat_workflows.py::care_task_steps / '+label,
                               'backend/care_workflow.py::RULES / '+label],'topic':care.display_label(label)}
    policies={'回報':(guidance.STAFF_STEPS,'backend/chat_workflows.py::STAFF_STEPS',('manager','caregiver')),
              '排程':(guidance.ASSIGN_STEPS,'backend/chat_workflows.py::ASSIGN_STEPS',('manager',)),
              '重新入所':(guidance.READMIT_STEPS,'backend/chat_workflows.py::READMIT_STEPS',('manager',))}
    if query in policies:
        content,source,roles=policies[query]
        if role in roles:
            return {'lines':[content],'sources':[source],'topic':query}
        return {'lines':['此項管理者操作不在你的權限內，請聯絡管理者。'],'sources':[],'topic':None}
    topics=['健康照護','疫苗','驅蟲','絕育','回報','傷病治療','更新疫苗紀錄']
    if role=='manager':
        topics+=['排程','重新入所']
    return {'lines':['目前知識庫沒有可核對的對應條目。可查詢：'+'、'.join(topics)+'。不提供診斷、用藥或個別動物事實。'],
            'sources':[],'topic':None}
