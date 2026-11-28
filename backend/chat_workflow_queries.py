"""Read-only, role-scoped queries over recorded task instances, not workflow guesses."""
import re
import care_workflow as care
import report_reversal as reversal

REQUEST = re.compile(r'^(?:查詢|查看)?(?:任務來源|實際後續任務|任務阻礙)\s+(?:任務\s*)?([A-Za-z0-9_:-]{1,160})[。?？]*$')
NAMES={'pending':'待辦','in_progress':'進行中','done':'已完成','cancelled':'已取消'}

def answer(db,uid,question,current,active=None,resolve=None,page=None):
    question=question.strip()
    # The manager's handover queue is based on recorded dependency edges,
    # not a predicted next step or all manually created tasks.
    if re.fullmatch(r'(?:查詢|查看|列出)?(?:目前)?(?:哪些)?(?:衍生任務尚未指派|尚未指派的衍生任務|待指派的衍生任務|待指派衍生任務)[。?？]*',question):
        if uid!=1:return '此交接清單限管理者查看；請聯絡管理者核對派工。'
        rows=db.execute("""SELECT DISTINCT t.task_id,t.label,t.earliest,a.name,a.id
            FROM weekly_report_dependencies d JOIN weekly_tasks t ON t.task_id=d.child_id
            JOIN weekly_tasks p ON p.task_id=d.parent_id
            JOIN weekly_reports r ON r.task_id=p.task_id JOIN animals a ON a.id=t.animal_id
            WHERE p.animal_id=t.animal_id AND a.is_active=1 AND p.state='done'
            AND substr(r.reported_at,1,10)>=a.intake_date AND t.state='pending'
            AND t.staff_id IS NULL ORDER BY t.earliest,t.task_id""").fetchall()
        lines=[f'尚未指派的實際衍生任務：{len(rows)} 項']
        lines.extend(f"{x['name']} #{x['id']}｜{care.display_label(x['label'])}｜最早 {x['earliest']}｜{x['task_id']}" for x in rows[:50])
        if len(rows)>50:lines.append('僅顯示前 50 項，請到資源配置核對完整清單。')
        return '\n'.join(lines)
    match=REQUEST.fullmatch(question)
    if match:
        tid=match[1]
    else:
        kind=re.search(r'任務來源|實際後續任務|任務阻礙',question)
        if not kind or not resolve:return None
        aid=resolve(db,question)
        if aid is None and page and page.task_id:
            t=db.execute('SELECT animal_id FROM weekly_tasks WHERE task_id=?',(page.task_id,)).fetchone()
            if t and (page.animal_id is None or page.animal_id==t[0]) and (active is None or active==t[0]):
                return answer(db,uid,kind[0]+' '+page.task_id,current)
            return '頁面任務與目前對話不一致，請重新選擇。'
        if aid is None and re.search(r'牠|它|這隻|該動物',question):aid=active
        if aid is None:return '請提供動物名稱、編號或任務 ID。'
        args=[aid]
        sql="""SELECT t.task_id,t.label,t.state,t.day FROM weekly_tasks t
            WHERE t.animal_id=?"""
        if uid!=1:
            sql+=' AND EXISTS(SELECT 1 FROM weekly_staff_accounts s WHERE s.user_id=? AND s.staff_id=t.staff_id)'
            args.append(uid)
        labels=[label for label in care.RULES if label in question or care.display_label(label) in question]
        if labels:
            sql+=' AND t.label IN ('+','.join('?' for _ in labels)+')';args.extend(labels)
        if kind[0]=='實際後續任務':sql+=" AND t.state='done'"
        rows=db.execute(sql+' ORDER BY t.day DESC,t.task_id',args).fetchall()
        if len(rows)!=1:
            return ('請指定一項任務 ID：'+'；'.join(f"{care.display_label(x['label'])} {x['task_id']}" for x in rows[:12])) if rows else '找不到可查看的指定任務；請核對任務 ID。'
        tid=rows[0]['task_id']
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
    seen=set()
    for group in groups:
        for child in group['tasks']:
            if child['state']=='cancelled': continue
            if group['uncertain'] or child['task_id'] in seen: continue
            seen.add(child['task_id'])
            count+=1
            if uid==1 or child['staff_id']==staff or child['staff_id'] is None:
                lines.append(care.display_label(child['label'])+' · '+NAMES.get(child['state'],child['state'])+' · '+('尚未指派' if child['staff_id'] is None else '已指派')+' · 最早 '+str(child['earliest']))
            else:
                lines.append('有其他照護人員負責的後續任務；請由管理者核對。')
    if not count: lines.append('目前沒有可證實的有效後續任務。')
    return '\n'.join(lines)
