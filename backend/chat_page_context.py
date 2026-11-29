"""Untrusted UI hints. Never use a page hint as an authorization grant."""
import re
from datetime import date
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class PageContext(BaseModel):
    model_config=ConfigDict(extra='forbid')
    page: Literal['animal_detail','animal_list','staff_home','resources','health','dashboard','other']
    animal_id:int|None=Field(default=None,gt=0)
    task_id:str|None=Field(default=None,max_length=200)
    selected_date:date|None=None
    intake_date:date|None=None
    filters:dict[str,str]=Field(default_factory=dict,max_length=12)

ANIMAL_REF=re.compile(r'^(?:請問|請|幫我|那|所以)?\s*(?:牠|它|這隻(?:動物)?|該動物)')
TASK_REF=re.compile(r'^(?:請|幫我|我要)?\s*回報\s*(?:這|該|目前)(?:項|個)?任務(?=\s|結果|[:：])')

def page_task(db, uid, page, active=None):
    if not page.task_id or page.page not in ('staff_home','resources','health'):
        return None
    task=db.execute("""SELECT t.*,a.intake_date,a.is_active FROM weekly_tasks t
        JOIN animals a ON a.id=t.animal_id WHERE t.task_id=?""",(page.task_id,)).fetchone()
    if not task or any(aid is not None and aid!=task['animal_id'] for aid in (page.animal_id,active)):
        raise ValueError('頁面任務與目前對話不一致，請重新選擇。')
    if page.intake_date and page.intake_date.isoformat()!=task['intake_date']:
        raise ValueError('頁面的入所期間已變更，請重新選擇')
    if page.selected_date and task['day'] and page.selected_date.isoformat()!=task['day']:
        raise ValueError('頁面任務日期已變更，請重新選擇')
    if uid!=1 and not db.execute("""SELECT 1 FROM weekly_staff_accounts a
        JOIN staff s ON s.id=a.staff_id AND s.profile_id=1 WHERE a.user_id=? AND a.staff_id=?""",
        (uid,task['staff_id'])).fetchone():
        raise ValueError('目前沒有可查看的動物紀錄或任務')
    return task

def contextualize(db,uid,q,page,active,resolve):
    animal_ref=ANIMAL_REF.match(q)
    task_ref=TASK_REF.match(q)
    if not animal_ref and not task_ref:
        return q
    # An explicitly identified animal has priority over all page hints.
    if resolve(db,q) is not None:
        return q
    aid=page.animal_id
    task=page_task(db,uid,page,active)
    if task:
        aid=task['animal_id']
    if aid is None:
        return q
    animal=db.execute('SELECT is_active,intake_date FROM animals WHERE id=?',(aid,)).fetchone()
    if not animal:
        raise ValueError('找不到指定動物，請重新選擇頁面')
    if page.intake_date is not None and page.intake_date.isoformat()!=animal['intake_date']:
        raise ValueError('頁面的入所期間已變更，請重新選擇')
    if task_ref and task and page.selected_date is not None and page.selected_date.isoformat()!=task['day']:
        raise ValueError('頁面任務日期已變更，請重新選擇')
    if uid!=1 and not db.execute("""SELECT 1 FROM weekly_tasks t JOIN weekly_staff_accounts s ON s.staff_id=t.staff_id
        WHERE t.animal_id=? AND s.user_id=? AND t.state!='cancelled'""",(aid,uid)).fetchone():
        raise ValueError('目前沒有可查看的動物紀錄')
    if active is not None and active!=aid:
        raise ValueError('目前頁面與對話的動物不同，請明確指定動物名稱或 #編號')
    if task_ref:
        if not animal['is_active'] or not task or task['state'] not in ('pending','in_progress'):
            raise ValueError('請先選擇尚未完成的任務，或提供任務 ID')
        # The canonical report route performs role, date, result and draft checks.
        return '回報 '+task['task_id']+' '+q[task_ref.end():].lstrip()
    return '動物 #'+str(aid)+' '+q[animal_ref.end():].lstrip()
