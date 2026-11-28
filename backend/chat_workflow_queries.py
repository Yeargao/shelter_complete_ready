"""Read-only, role-scoped queries over recorded task instances, not workflow guesses."""
import re
import care_workflow as care
import report_reversal as reversal

REQUEST = re.compile(r'^(?:查詢|查看)?(?:任務來源|實際後續任務|任務阻礙)\s+(?:任務\s*)?([A-Za-z0-9_:-]{1,160})[。?？]*$')
NAMES={'pending':'待辦','in_progress':'進行中','done':'已完成','cancelled':'已取消'}

def answer(db,uid,question,current):
    match=REQUEST.fullmatch(question.strip())
    if not match:
        return None
    tid=match[1]
    t=db.execute("""SELECT t.*,a.is_active,a.intake_date
        FROM weekly_tasks t JOIN animals a ON a.id=t.animal_id
        WHERE t.task_id=?""",(tid,)).fetchone()
    if not t:
        return '找不到可查看的指定任務；請核對任務 ID。'
    staff=None
    if uid!=1:
        account=db.execute('SELECT staff_id FROM weekly_staff_accounts WHERE user_id=?',(uid,)).fetchone()
        staff=account[0] if account else None
        if staff is None or t['staff_id']!=staff:
            return '找不到可查看的指定任務；請核對任務 ID。'
    label=care.display_label(t['label'])
    if '任務阻礙' in question:
        if not t['is_active']: reason='動物已離所'
        elif t['state']=='cancelled': reason='任務已取消'
        elif t['state']=='done': reason='任務已完成'
        elif t['earliest']>current.isoformat(): reason='最早可執行日期為 '+t['earliest']
        elif t['staff_id'] is None or not t['day']: reason='尚未指派完整時段'
        elif t['day']!=current.isoformat(): reason='任務安排於 '+t['day']
        else: reason='未發現上述阻礙；其他排程限制請由正式操作入口核對'
        return label+'：'+reason
    if '任務來源' in question:
        records=list(db.execute("""SELECT p.label,p.staff_id,r.reported_at
            FROM weekly_report_dependencies d JOIN weekly_tasks p ON p.task_id=d.parent_id
            JOIN weekly_reports r ON r.task_id=p.task_id
            WHERE d.child_id=? AND p.animal_id=? AND p.state='done'
            AND substr(r.reported_at,1,10)>=? ORDER BY r.reported_at,p.task_id""",
            (reversal.root(tid),t['animal_id'],t['intake_date'] or '')))
        lines=[label+'｜目前入所日期後可核對的有效回報來源：'+str(len(records))+' 筆']
        hidden=0
        for r in records:
            if uid==1 or r['staff_id']==staff:
                lines.append(care.display_label(r['label'])+' · '+r['reported_at'][:10])
            else: hidden+=1
        if hidden: lines.append(str(hidden)+' 筆來源由其他照護人員處理；詳細內容請由管理者核對。')
        if not records: lines.append('沒有可證實的有效回報來源；可能是手動建立或舊資料，不推測來源。')
        return '\n'.join(lines)
    report=db.execute('SELECT reported_at FROM weekly_reports WHERE task_id=?',(tid,)).fetchone()
    if not report or report[0][:10]<(t['intake_date'] or ''):
        return label+'｜目前沒有可證實的本次入所期間有效回報，不能推定實際後續任務。'
    groups=reversal.dependencies(db,t)
    lines=[label+'｜實際後續任務（非理論流程）']
    count=0
    for group in groups:
        for child in group['tasks']:
            if child['state']=='cancelled': continue
            if group['uncertain']: continue
            count+=1
            if uid==1 or child['staff_id']==staff or child['staff_id'] is None:
                lines.append(care.display_label(child['label'])+' · '+NAMES.get(child['state'],child['state'])+' · '+('尚未指派' if child['staff_id'] is None else '已指派')+' · 最早 '+str(child['earliest']))
            else:
                lines.append('有其他照護人員負責的後續任務；請由管理者核對。')
    if not count: lines.append('目前沒有可證實的有效後續任務。')
    return '\n'.join(lines)
