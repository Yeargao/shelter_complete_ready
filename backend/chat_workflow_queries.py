"""Read-only, role-scoped queries over recorded task instances, not workflow guesses."""
import re
from datetime import date
from fastapi import HTTPException
from chat_page_context import page_task
from task_instance_graph import reachable, current_edges
import care_workflow as care
import report_reversal as reversal

TOPICS = r'收回回報能力|任務來源|實際後續任務|任務阻礙|任務依賴|前置任務|入所期間|任務完成狀態'
REQUEST = re.compile(rf'^(?:查詢|查看)?(?:{TOPICS})\s+(?:任務\s*)?([A-Za-z0-9_:-]{{1,160}})[。?？]*$')
PLACEMENT = re.compile(r'^核對指派\s+(?:任務\s*)?([A-Za-z0-9_:-]{1,160})\s+員工\s*#(\d{1,6})\s+(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2})[。?？]*$')
NAMES={'pending':'待辦','in_progress':'進行中','done':'已完成','cancelled':'已取消'}

def answer(db,uid,question,current,active=None,resolve=None,page=None,check_placement=None):
    question=question.strip()
    if re.fullmatch(r'(?:查詢|查看|核對)歷史遷移(?:證據|完整性)?[。?？]*',question):
        if uid!=1:return '只有管理者可核對歷史遷移。'
        manifest=reversal.recovery.historical_recovery.verify(db,True)
        return ('歷史遷移封存：'+str(manifest['archived_rows'])+' 筆｜完整性 '+('一致' if manifest['archive_integrity'] else '須核對')+
                '。舊資料來源尚未證實，不授權自動更正。')
    projection=re.fullmatch(r'(?:查詢|查看|核對)事件投影\s*#?(\d{1,12})[。?？]*',question)
    if projection:
        if uid!=1: return '只有管理者可查核事件投影。'
        try: p=reversal.recovery.recovery_projection.verify(db,int(projection[1]),True)
        except ValueError as exc: return str(exc)
        m=p['metrics']
        return ('事件投影'+('一致' if p['matches'] else '須核對')+'｜版本 '+str(p['aggregate_version'])+
                '｜未結案異常 '+str(m['unresolved_issues'])+' 筆｜任務工時 '+str(sum(x['quarters'] for x in m['assigned_quarters'])*15)+
                ' 分鐘。此為遷移後觀測資料，並非所有歷史入所期間的重建。')
    facts=re.fullmatch(r'(?:查詢|查看)照護事實\s*#?(\d{1,12})[。?？]*',question)
    if facts:
        if uid!=1: return '照護事實核對限管理者；請使用工作台申請更正。'
        items=[x for x in reversal.recovery.fact_reviews(db,True) if x['animal_id']==int(facts[1])]
        return '照護事實：'+str(len(items))+' 筆。'+''.join('\n'+x['kind']+'｜'+x['status'] for x in items[:50])+'\n更正日期或核對實際照護請至資源配置。聊天查詢不修改醫療紀錄。'
    if re.fullmatch(r'(?:查詢|查看|列出)?(?:我的|所有)?更正申請(?:狀態)?[。?？]*',question):
        records=reversal.recovery.requests(db,uid,uid==1)
        return '更正申請：'+str(len(records))+' 筆\n'+'\n'.join(str(r['task_id'])+'｜'+{'pending':'待審核','approved':'已核准','rejected':'未通過','withdrawn':'已撤回','obsolete':'已失效'}.get(r['status'],r['status']) for r in records[:50])
    placement=PLACEMENT.fullmatch(question)
    if placement and check_placement:
        if uid!=1:return '只有管理者可核對派工。'
        try:
            blockers=check_placement(db,placement[1],int(placement[2]),date.fromisoformat(placement[3]),placement[4])
        except HTTPException as exc:
            return '指派阻礙：'+str(exc.detail)
        if blockers:
            return '指派阻礙：'+'；'.join(blockers)
        return '此指派符合目前的正式驗證條件。請至資源配置確認儲存。'
    # The manager's handover queue is based on recorded dependency edges,
    # not a predicted next step or all manually created tasks.
    if re.fullmatch(r'(?:查詢|查看|列出)?(?:目前)?(?:哪些)?(?:衍生任務尚未指派|尚未指派的衍生任務|待指派的衍生任務|待指派衍生任務)[。?？]*',question):
        if uid!=1:return '此交接清單限管理者查看；請聯絡管理者核對派工。'
        rows=[]
        for animal in db.execute('SELECT id,name FROM animals WHERE is_active=1'):
            seen=set()
            for edge in current_edges(db,animal['id'],include_schedule=True):
                if edge['child_state']!='pending' or edge['child_staff'] is not None or edge['child_id'] in seen:continue
                seen.add(edge['child_id'])
                rows.append({'task_id':edge['child_id'],'label':edge['child_label'],'earliest':edge['earliest'],'name':animal['name'],'id':animal['id']})
        rows.sort(key=lambda x:(x['earliest'],x['task_id']))
        lines=[f'尚未指派的實際衍生任務：{len(rows)} 項']
        lines.extend(f"{x['name']} #{x['id']}｜{care.display_label(x['label'])}｜最早 {x['earliest']}｜{x['task_id']}" for x in rows[:50])
        if len(rows)>50:lines.append('僅顯示前 50 項，請到資源配置核對完整清單。')
        return '\n'.join(lines)
    match=REQUEST.fullmatch(question)
    if match:
        tid=match[1]
    else:
        kind=re.search(TOPICS,question)
        if not kind or not resolve:return None
        aid=resolve(db,question)
        if aid is None and page and page.task_id:
            t=page_task(db,uid,page,active)
            if t:
                return answer(db,uid,kind[0]+' '+t['task_id'],current)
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
    if '收回回報能力' in question:
        r=db.execute('SELECT * FROM weekly_reports WHERE task_id=?',(tid,)).fetchone()
        if not r: return '沒有有效回報。'
        policy=reversal.status(db,{**dict(r),'animal_id':t['animal_id'],'is_active':t['is_active']},staff,current.isoformat())
        if policy['allowed']: return '可進入收回預覽；請在正式操作頁面確認最新影響。'
        return '不可直接收回：'+str(policy['reason'] or '須核對')+'。'+('請於工作台申請更正。' if uid!=1 else '請於資源配置核對更正申請。')
    if '任務完成狀態' in question:
        return label+'｜'+NAMES.get(t['state'],t['state'])
    if '入所期間' in question:
        return label+'｜本次入所日期：'+(t['intake_date'] or '無紀錄')+'｜'+('在所' if t['is_active'] else '已離所')
    if '任務依賴' in question or '前置任務' in question:
        upstream,downstream=reachable(db,t)
        directions=[('前置',upstream)]
        if '任務依賴' in question:
            directions.append(('後續',downstream))
        lines=[label+'｜本次入所期間的回報依賴']
        for direction,edges in directions:
            if not edges:
                lines.append(direction+'：無已記錄依賴')
            private=False
            for edge in edges[:50]:
                if uid!=1 and (edge['parent_staff']!=staff or edge['child_staff'] not in (staff,None)):
                    private=True
                    continue
                parent=care.display_label(edge['parent_label'])
                child=care.display_label(edge['child_label'])
                state=NAMES.get(edge['child_state'],edge['child_state'])
                lines.append(f"{direction}：{parent} {edge['parent_id']} → {child} {edge['child_id']}（{state}）")
            if private:lines.append('部分依賴由其他照護人員處理，請由管理者核對。')
            if len(edges)>50:lines.append('僅顯示前 50 筆依賴。')
        return '\n'.join(lines)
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
        records=[{'label':e['parent_label'],'staff_id':e['parent_staff'],'reported_at':e['reported_at']} for e in current_edges(db,t['animal_id']) if e['child_id']==tid]
        records.sort(key=lambda r:r['reported_at'])
        lines=[label+'｜目前入所日期後可核對的有效回報來源：'+str(len(records))+' 筆']
        hidden=0
        for r in records:
            if uid==1 or r['staff_id']==staff:
                lines.append(care.display_label(r['label'])+' · '+r['reported_at'][:10])
            else: hidden+=1
        if hidden: lines.append(str(hidden)+' 筆來源由其他照護人員處理；詳細內容請由管理者核對。')
        if not records: lines.append('沒有可證實的有效回報來源；可能是手動建立或舊資料，不推測來源。')
        return '\n'.join(lines)
    edges=[e for e in current_edges(db,t['animal_id'],include_schedule=True) if e['parent_id']==tid]
    lines=[label+'｜實際後續任務（非理論流程）']
    count=0
    seen=set()
    for e in edges:
        if e['child_id'] in seen:continue
        seen.add(e['child_id']);count+=1
        if uid==1 or e['child_staff'] in (staff,None):
            lines.append(care.display_label(e['child_label'])+' · '+NAMES.get(e['child_state'],e['child_state'])+' · '+('尚未指派' if e['child_staff'] is None else '已指派')+' · 最早 '+str(e['earliest']))
        else:lines.append('有其他照護人員負責的後續任務；請由管理者核對。')
    if not count: lines.append('目前沒有可證實的有效後續任務。')
    return '\n'.join(lines)



def dispatch(db,uid,question,current,active=None,resolve=None,page=None,check_placement=None):
    """Server-owned trace name after actual authorized read; not a model proposal."""
    result=answer(db,uid,question,current,active,resolve,page,check_placement)
    if result is None:return None
    q=question.strip()
    if re.fullmatch(r'(?:查詢|查看|列出)?(?:我的|所有)?更正申請(?:狀態)?[。?？]*',q):
        name='list_correction_requests'
    elif REQUEST.fullmatch(q) and '收回回報能力' in q:
        name='query_reversal_capability'
    elif uid==1 and re.fullmatch(r'(?:查詢|查看|核對)歷史遷移(?:證據|完整性)?[。?？]*',q):
        name='verify_legacy_recovery'
    else:name='query_shelter'
    return {'function':name,'answer':result}
