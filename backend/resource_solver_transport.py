"""Draft boundary for native scheduling worker; no DB, photos or network.

Parent derives legal windows/limits using existing scheduling rules. Preserve
order and types across JSON. A measured reserve is mandatory before activation.
Installed by phase6; worker activation remains opt-in.
"""
import json
import math
from datetime import date

TASK_FIELDS=('task_id','quarters','state','locked','staff_id','day','start','is_active',
             'earliest','skill','due','priority','reason','animal_name','label')
IPC_LIMIT=2*1024*1024


def encode_inputs(tasks,workers,shifts,days,policy,time_limit,diagnostics,*,today,windows,daily_limit,local_stability=False,frozen_pending=(),leave_start_floor=None):
    payload={
        'tasks':[{**{k:t[k] for k in TASK_FIELDS},'animal_id':t.get('animal_id'),
                  'recurring':t.get('recurring')} for t in tasks],
        'workers':list(workers),
        'shifts':[[sid,day,{'attending':s['attending'],'skills':list(s['skills']),
                           'windows':[list(w) for w in windows(s)],'limit':daily_limit(s)}]
                  for (sid,day),s in shifts.items()],
        'days':list(days),'today':today.isoformat(),'policy':policy,'time_limit':time_limit,
        'diagnostics':diagnostics is not None,'local_stability':local_stability,
        'frozen_pending':sorted(frozen_pending),'leave_start_floor':leave_start_floor,
    }
    if len(json.dumps(payload,ensure_ascii=True,allow_nan=False).encode())>IPC_LIMIT:
        raise ValueError('Scheduling IPC exceeds bound')
    return payload


def execute(payload,solve):
    """Run the exact extracted solver body with a pure worker-side context."""
    from fastapi import HTTPException
    current=date.fromisoformat(payload['today'])
    def today():return current
    def placement(t):return (t['staff_id'],t['day'],t['start'])
    def fixed_task(t):return t['day'] is not None and (t['locked'] or t['state'] in {'done','in_progress'} or t['day']<current.isoformat())
    def eligible(t,s,day):return t['skill'] in s['skills'] and (t['is_active'] or t['state']=='done' or day<current.isoformat())
    def windows(s):return [tuple(w) for w in s['windows']]
    def daily_limit(s):return s['limit']
    shifts={(sid,day):s for sid,day,s in payload['shifts']}
    diagnostics={} if payload['diagnostics'] else None
    try:
        changes,status=solve(payload['tasks'],dict.fromkeys(payload['workers']),shifts,payload['days'],payload['policy'],payload['time_limit'],diagnostics,local_stability=payload['local_stability'],frozen_pending=payload['frozen_pending'],leave_start_floor=payload['leave_start_floor'],today=today,placement=placement,fixed_task=fixed_task,eligible=eligible,windows=windows,daily_limit=daily_limit)
    except HTTPException as exc:
        if exc.status_code not in (409,500) or not isinstance(exc.detail,str):raise
        return {'http_error':exc.status_code,'detail':exc.detail}
    return {'changes':changes,'status':status,'diagnostics':diagnostics}


def decode_result(result,diagnostics,*,leave=False):
    """Validate the worker envelope, restore placements; parent retains CAS."""
    from fastapi import HTTPException
    if 'http_error' in result:
        if set(result)!={'http_error','detail'} or result['http_error'] not in (409,500) or not isinstance(result['detail'],str):raise ValueError('Invalid solver error')
        raise HTTPException(result['http_error'],result['detail'])
    if set(result)!={'changes','status','diagnostics'} or result['status'] not in ('OPTIMAL','FEASIBLE','INFEASIBLE','UNKNOWN','MODEL_INVALID'):
        raise ValueError('Invalid solver result')
    def pos(value):
        if not isinstance(value,(list,tuple)) or len(value)!=3:raise ValueError('Invalid placement')
        sid,day,start=value
        if sid is None and day is None and start is None:return (None,None,None)
        if type(sid) is not int or sid<1 or not isinstance(day,str) or date.fromisoformat(day).isoformat()!=day or type(start) is not int or not 0<=start<96:raise ValueError('Invalid placement')
        return (sid,day,start)
    changes=result['changes']
    if leave:
        if not isinstance(changes,dict):raise ValueError('Invalid leave result')
        changes={k:pos(v) for k,v in changes.items()}
    else:
        if not isinstance(changes,list):raise ValueError('Invalid solver changes')
        changes=[{**v,'before':pos(v['before']),'after':pos(v['after'])} for v in changes]
    if diagnostics is not None:
        if not isinstance(result['diagnostics'],dict):raise ValueError('Missing diagnostics')
        diagnostics.update(result['diagnostics'])
    return changes,result['status']


def measured_reserve_mib(raw):
    """No guessed default. Operator must calibrate against actual worker peak."""
    if raw is None or not raw.isascii() or not raw.isdecimal() or not 0<int(raw)<=4096:
        raise ValueError('Measured solver reserve required')
    return int(raw)
