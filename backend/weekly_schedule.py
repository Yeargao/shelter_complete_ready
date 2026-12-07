
"""Seven-day scheduling. Plan generation and persistence are separate operations."""
from collections import defaultdict
from datetime import date, datetime, timedelta
import hashlib
import json
import math
import os
import time
from uuid import uuid4
from typing import Literal
from zoneinfo import ZoneInfo

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response
from pydantic import BaseModel, Field
from report_notes import OptionalNote
import llm_service
import chat_telemetry
import care_workflow as care
import report_reversal as reversal
from weekly_schema import migrate_schema
import staff_leave
from consistency_audit import rule_finding
from task_instance_graph import assignment_conflicts, current_projection, scoped_walk
from local_schedule_policy import (local_schedule_enabled, local_unresolved_tasks, staff_event_scope,
                                   current_conflicts, expansion_candidates, task_event_scope,
                                   backlog_snapshot, validate_candidate_changes, candidate_conflicts)

def earliest_allows(task, day):
    """The existing hard scheduling boundary, shared by placement/start/solve."""
    return day >= task['earliest']


def _configure_leave_fallback_preference(model, choices, days, workers):
    """Soft preferences only; every affected task remains mandatory in solve()."""
    if not choices or not days or not workers:
        return
    day_index = {day: i for i, day in enumerate(days)}
    staff_rank = {sid: i for i, sid in enumerate(sorted(workers))}
    count = len(choices)
    horizon = len(days) * 96 - 1
    periods = defaultdict(list)
    time_costs = []
    staff_costs = []
    # choices preserves dispose_leave_tasks' deadline/priority/task-ID order.
    for index, (tid, options) in enumerate(choices.items()):
        chosen_time = model.new_int_var(0, horizon, f'leave_time_{index}')
        chosen_staff = model.new_int_var(0, len(staff_rank)-1, f'leave_staff_{index}')
        for option, (use, sid, day, start, lo, hi) in enumerate(options):
            model.add(chosen_time == day_index[day]*96 + start).only_enforce_if(use)
            model.add(chosen_staff == staff_rank[sid]).only_enforce_if(use)
            if hi <= 48:
                periods[sid, day, 0].append(use)
            elif lo >= 48:
                periods[sid, day, 1].append(use)
            else:
                # The existing AM/PM rule uses start >= 48, not the window's
                # start or its end. A window may straddle noon.
                am = model.new_bool_var(f'leave_am_{index}_{option}')
                pm = model.new_bool_var(f'leave_pm_{index}_{option}')
                model.add(am + pm == use)
                model.add(start < 48).only_enforce_if(am)
                model.add(start >= 48).only_enforce_if(pm)
                periods[sid, day, 0].append(am)
                periods[sid, day, 1].append(pm)
        time_costs.append((count-index)*chosen_time)
        staff_costs.append(chosen_staff)
    occupied = []
    for index, members in enumerate(periods.values()):
        used = model.new_bool_var(f'leave_period_{index}')
        model.add_max_equality(used, members)
        occupied.append(used)
    reused = model.new_int_var(0, count, 'leave_reused_periods')
    model.add(reused == count - sum(occupied))
    # First minimize reuse of the same employee's AM/PM period; then favor
    # earlier placements for the ordered tasks and finally lower staff IDs.
    # Keep objective coefficients within signed 64-bit CP-SAT limits.
    staff_bound = count*(len(staff_rank)-1)
    time_bound = horizon*count*(count+1)//2
    secondary_bound = time_bound*(staff_bound+1) + staff_bound
    if (count+1)*(secondary_bound+1) < 2**62:
        model.minimize(reused*(secondary_bound+1)
                       + sum(time_costs)*(staff_bound+1) + sum(staff_costs))
    else:
        # Extremely large batches retain the primary preference, without
        # constructing an overflowing objective. Hard constraints are unchanged.
        model.minimize(reused)


def local_expansion_skip_reason(boundary_count, affected_count, movable_count, available_seconds):
    """Explain the existing bounded expansion gate without changing its policy."""
    if boundary_count == 0:
        return 'no_candidate_boundary'
    if boundary_count > 32:
        return 'boundary_cap_exceeded'
    if affected_count + boundary_count >= movable_count:
        return 'would_cover_all_movable'
    if available_seconds < 0.01:
        return 'expansion_budget_exhausted'
    return None


def duration_estimate(nominal, samples, quantile=0.9, minimum_samples=10):
    """Offline conservative estimate, in quarter-hours, not measured labor.

    Reject invalid sample values instead of turning missing data into zero.
    Never reduce a nominal duration; rest buffers remain separate.
    """
    if not isinstance(nominal,int) or isinstance(nominal,bool) or nominal<1:
        raise ValueError('invalid nominal duration')
    if (type(quantile) not in (float,int) or not 0<quantile<=1
            or type(minimum_samples) is not int or minimum_samples<1):
        raise ValueError('invalid estimation policy')
    clean=sorted(x for x in samples if isinstance(x,int) and not isinstance(x,bool) and x>0)
    enough=len(clean)>=minimum_samples
    estimate=max(nominal,clean[math.ceil(quantile*len(clean))-1]) if enough else nominal
    return {'quarters':estimate,'nominal':nominal,'sample_count':len(clean),
            'missing_or_invalid':len(samples)-len(clean),'quantile':quantile,
            'source':'sample_quantile' if enough else 'nominal_fallback'}


def mount(legacy):
    router = APIRouter(prefix='/api/schedule')
    from resource_initial_dispatch import DispatchRegistry,DispatchConflict,DispatchCapacity
    initial_dispatch=DispatchRegistry()
    TAIPEI = ZoneInfo('Asia/Taipei')
    INACTIVE = {'done', 'cancelled'}
    # Retired only from the weekly resource scheduling workflow; keep legacy clinical history.
    retired_labels = {'疫苗紀錄待確認','補做驅蟲'}
    schedule_catalog = {label: spec for label, spec in legacy.TASK_CATALOG.items() if label not in retired_labels}


    def migrate(db, import_legacy=True):
        migrate_schema(db)
        if import_legacy and db.execute("INSERT OR IGNORE INTO weekly_schedule_migrations VALUES ('legacy_assignments')").rowcount:
            for offset, staff in enumerate(db.execute('SELECT id FROM staff WHERE profile_id=1 ORDER BY id LIMIT 5')):
                db.execute('INSERT OR IGNORE INTO weekly_staff_accounts VALUES (?,?)', (offset+2, staff['id']))
            for old in db.execute("""SELECT a.*, o.state AS old_state, o.result AS old_result, o.note AS old_note,
                    o.updated_at, m.due_date FROM assignment_snapshot a LEFT JOIN task_overrides o
                    ON o.animal_id=a.animal_id AND o.label=a.label LEFT JOIN task_metadata m ON m.task_id=a.task_id
                    WHERE a.staff_id IS NOT NULL AND a.date IS NOT NULL AND a.start_time IS NOT NULL
                    ORDER BY a.date DESC, a.task_id"""):
                if not old['animal_id'] or old['label'] not in legacy.TASK_CATALOG or old['old_state'] == 'removed':
                    continue
                _, skill, default_hours, urgent = legacy.TASK_CATALOG[old['label']]
                state = 'done' if old['old_state']=='done' else 'pending'
                try:
                    start = slot(old['start_time'])
                    date.fromisoformat(old['date'])
                except (HTTPException,ValueError):
                    continue
                tid = old['task_id']
                if state == 'pending' and '@' in tid and old['label'] not in ('基礎驅蟲','疫苗施打'):
                    tid = tid.split('@',1)[0]
                imported = db.execute("""INSERT OR IGNORE INTO weekly_tasks
                    (task_id,animal_id,label,skill,priority,quarters,earliest,due,day,staff_id,start,state,locked)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (tid,old['animal_id'],old['label'],skill,0 if urgent else 3,quarters(old['hours'] or default_hours),
                     old['date'],old['due_date'],old['date'],old['staff_id'],start,state,old['locked'])).rowcount
                if imported and state == 'done' and old['updated_at']:
                    db.execute('INSERT OR IGNORE INTO weekly_reports VALUES (?,?,?,?,?)',
                               (tid,old['staff_id'],old['old_result'] or 'done',old['old_note'] or '',old['updated_at']))

    def today():
        return datetime.now(TAIPEI).date()


    def week_days(value, rolling=False):
        start = value if rolling else value - timedelta(days=value.weekday())
        return [(start + timedelta(days=n)).isoformat() for n in range(7)]


    def quarters(value):
        return math.ceil(float(value) * 4)


    def clock(value):
        return legacy.quarter_time(value) if value is not None else None


    def slot(value):
        if len(value) != 5 or value[2] != ':' or not (value[:2]+value[3:]).isdigit():
            raise HTTPException(422, '時間格式須為 HH:MM')
        hour, minute = map(int, value.split(':'))
        if hour > 23 or minute not in (0, 15, 30, 45):
            raise HTTPException(422, '請選擇 15 分鐘時間格')
        return hour * 4 + minute // 15


    def rows(db, sql, params=()):
        return [dict(r) for r in db.execute(sql, params)]


    def audit_task(db, task, uid, operation, extra=None):
        reversal.recovery.recovery_projection.audit(db,task,uid,'admin' if uid==1 else 'employee',operation)
        payload = {'task': dict(task), **(extra or {})}
        db.execute("""INSERT INTO weekly_task_operation_history(task_id,user_id,operation,occurred_at,before_payload)
            VALUES (?,?,?,?,?)""", (task['task_id'],uid,operation,datetime.now(TAIPEI).isoformat(),
                                     json.dumps(payload,ensure_ascii=False)))

    def event_state(db, monday):
        event = db.execute('SELECT COALESCE(MAX(id),0) FROM weekly_events').fetchone()[0]
        applied = db.execute('SELECT * FROM weekly_applied WHERE week=?', (monday,)).fetchone()
        return event, ('needs_update' if not applied or applied['event_id'] != event else 'applied')


    def shifts_for(db, days):
        workers = {w['id']: legacy.staff_row(w) for w in db.execute('SELECT * FROM staff WHERE profile_id=1')}
        overrides = {(s['staff_id'], s['day']): s for s in rows(db, 'SELECT * FROM staff_daily_shifts WHERE day BETWEEN ? AND ?', (days[0], days[-1]))}
        leaves = staff_leave.leave_by_date(db, days[0], days[-1])
        shifts = {}
        for worker_id, worker in workers.items():
            for day in days:
                shifts[worker_id, day] = {**worker, **overrides.get((worker_id, day), {}),
                                          "leave": leaves.get((worker_id, day), staff_leave.empty_leave())}
        return workers, shifts


    def populate(db, days, *, reschedule_overdue=False):
        present = today().isoformat()
        if days[-1] < present:
            return
        # Preserve existing vaccine-check assignments by using the remaining check label.
        # Do not create duplicates when a replacement check already exists.
        db.execute("""UPDATE weekly_tasks AS old SET label='確認疫苗紀錄'
            WHERE old.label='疫苗紀錄待確認' AND old.state IN ('pending','in_progress')
            AND NOT EXISTS (SELECT 1 FROM weekly_tasks current WHERE current.animal_id=old.animal_id
                AND current.label='確認疫苗紀錄' AND current.state IN ('pending','in_progress','done'))
            AND old.task_id=(SELECT preferred.task_id FROM weekly_tasks preferred
                WHERE preferred.animal_id=old.animal_id AND preferred.label='疫苗紀錄待確認'
                AND preferred.state IN ('pending','in_progress')
                ORDER BY (preferred.state='in_progress') DESC,(preferred.staff_id IS NOT NULL) DESC,
                    preferred.day DESC,preferred.task_id LIMIT 1)""")
        # Only an explicit optimization request may requeue overdue assigned work.
        if reschedule_overdue:
            db.execute("""INSERT OR IGNORE INTO weekly_tasks
                (task_id,animal_id,label,skill,priority,quarters,earliest,due,note)
                SELECT 'carry:'||t.task_id,t.animal_id,t.label,t.skill,t.priority,t.quarters,?,t.due,t.note
                FROM weekly_tasks t JOIN animals a ON a.id=t.animal_id
                WHERE a.is_active=1 AND t.label='健康問題追蹤' AND t.state='pending' AND t.day<?
                  AND t.task_id=(SELECT latest.task_id FROM weekly_tasks latest
                    WHERE latest.animal_id=t.animal_id AND latest.label=t.label AND latest.state='pending' AND latest.day<?
                    ORDER BY latest.day DESC,latest.task_id LIMIT 1)
                  AND NOT EXISTS (SELECT 1 FROM weekly_tasks carry WHERE carry.task_id='carry:'||t.task_id)
                  AND NOT EXISTS (SELECT 1 FROM weekly_tasks live
                    WHERE live.animal_id=t.animal_id AND live.label=t.label AND live.state IN ('pending','in_progress')
                      AND (live.day IS NULL OR live.day>=?))
                """, (present,present,present,present))
        active = rows(db, 'SELECT * FROM animals WHERE is_active=1')
        # Recover readmission work when an older database is first opened.
        for a in active:
            stay=db.execute('SELECT MAX(id) FROM animal_stay_history WHERE animal_id=?',(a['id'],)).fetchone()[0]
            if stay and not db.execute('SELECT 1 FROM deworming_events WHERE animal_id=? AND intake_date=?',(a['id'],a['intake_date'])).fetchone():
                if not db.execute("SELECT 1 FROM weekly_tasks WHERE animal_id=? AND label='基礎驅蟲' AND state IN ('pending','in_progress')",(a['id'],)).fetchone():
                    start=max(present,a['intake_date'] or present)
                    db.execute("""INSERT OR IGNORE INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due)
                        VALUES (?,?,'基礎驅蟲','health:observation',3,2,?,?)""",(f'readmit:{stay}',a['id'],start,start))
        for animal in active:
            if animal['health_status'] not in ('sick','injured','serious'):
                continue
            event = db.execute("""SELECT id,created_at FROM weekly_events WHERE animal_id=? AND
                event IN ('sick','injured','serious') ORDER BY id DESC LIMIT 1""", (animal['id'],)).fetchone()
            label = '優先確認健康狀況'
            if not event or db.execute("""SELECT 1 FROM weekly_tasks WHERE animal_id=?
                    AND label IN ('優先確認健康狀況','健康問題追蹤','術後健康追蹤') AND state IN ('pending','in_progress')
                    AND (day IS NULL OR day>=?)""", (animal['id'],present)).fetchone():
                continue
            if db.execute("""SELECT 1 FROM weekly_reports r JOIN weekly_tasks t ON t.task_id=r.task_id
                    WHERE t.animal_id=? AND t.label=? AND datetime(r.reported_at)>=?""",
                    (animal['id'],label,event['created_at'])).fetchone():
                continue
            _, skill, hours, _ = legacy.TASK_CATALOG[label]
            db.execute("""INSERT OR IGNORE INTO weekly_tasks
                (task_id,animal_id,label,skill,priority,quarters,earliest,due)
                VALUES (?,?,?,?,0,?,?,?)""",
                (f"health-event:{event['id']}",animal['id'],label,skill,quarters(hours),max(present,animal['intake_date'] or present),present))
        overrides = {(r['animal_id'], r['label']): r['state'] for r in db.execute('SELECT * FROM task_overrides')}
        intakes = {a['id']:a['intake_date'] or present for a in active}
        health_labels = set(care.GROUPS['健康照護'])
        for task in legacy.build_tasks(active, overrides):
            if task['label'] == '疫苗紀錄待確認':
                label = '確認疫苗紀錄'
                _, skill, hours, _ = schedule_catalog[label]
                # A completed check is sufficient even when the historical injection date is unknown.
                if db.execute("""SELECT 1 FROM weekly_tasks WHERE animal_id=?
                    AND label IN ('確認疫苗紀錄','疫苗紀錄待確認') AND state='done'""", (task['animal_id'],)).fetchone():
                    continue
                task = {**task, 'label':label, 'id':f"{task['animal_id']}:{label}", 'skill':skill, 'hours':hours}
            if task['label']=='基礎驅蟲':
                aid=task['animal_id']
                history=db.execute('SELECT 1 FROM animal_stay_history WHERE animal_id=?',(aid,)).fetchone()
                existing=db.execute("""SELECT 1 FROM weekly_tasks WHERE animal_id=? AND label IN
                    ('確認驅蟲紀錄','基礎驅蟲','更新驅蟲紀錄','更新驅蟲狀態')
                    AND state IN ('pending','in_progress')""",(aid,)).fetchone()
                if not history and not existing:
                    if db.execute("SELECT 1 FROM weekly_tasks WHERE animal_id=? AND label='確認驅蟲紀錄' AND state='done'",(aid,)).fetchone():
                        continue
                    label='確認驅蟲紀錄'
                    _,skill,hours,_=schedule_catalog[label]
                    task={**task,'label':label,'id':f"{aid}:{label}",'skill':skill,'hours':hours,'due_date':None}
            if task['label'] not in schedule_catalog:
                continue
            group=next((labels for labels in care.GROUPS.values() if task['label'] in labels),())
            if group:
                marks=','.join('?' for _ in group)
                if db.execute(f"""SELECT 1 FROM weekly_tasks WHERE animal_id=? AND label IN ({marks})
                    AND label!=? AND state IN ('pending','in_progress') AND NOT EXISTS (SELECT 1 FROM weekly_tasks c WHERE c.task_id='carry:'||weekly_tasks.task_id)""",(task['animal_id'],*group,task['label'])).fetchone():
                    continue
            pending = db.execute("""SELECT task_id,day FROM weekly_tasks WHERE animal_id=? AND label=?
                          AND state IN ('pending','in_progress') ORDER BY day IS NULL DESC, day DESC""",
                          (task['animal_id'], task['label'])).fetchone()
            if pending and (not reschedule_overdue or task['label'] not in health_labels or not pending['day'] or pending['day']>=present):
                continue
            earliest = max(present,intakes[task['animal_id']])
            if task['label'] == '疫苗施打' and task['due_date']:
                earliest = max(earliest, task['due_date'])
            db.execute("""INSERT OR IGNORE INTO weekly_tasks
                (task_id,animal_id,label,skill,priority,quarters,earliest,due)
                VALUES (?,?,?,?,?,?,?,?)""",
                (f"carry:{pending['task_id']}" if pending else task['id'],
                 task['animal_id'], task['label'], task['skill'], 3 if task['label']=='基礎驅蟲' else task['priority'],
                 quarters(task['hours']), earliest, task['due_date']))


    def tasks_for(db, days):
        placeholders = ','.join('?' for _ in schedule_catalog)
        tasks = rows(db, f"""SELECT t.*, a.name AS animal_name, a.is_active, a.species, a.breed,
                                  a.age_months, a.health_status, a.photo_url, a.intake_date
            FROM weekly_tasks t JOIN animals a ON a.id=t.animal_id
            WHERE t.label IN ({placeholders}) AND (t.day BETWEEN ? AND ? OR
                (t.day IS NULL AND t.earliest<=?)) ORDER BY t.priority,t.task_id""",
            (*schedule_catalog, days[0], days[-1], days[-1]))
        for task in tasks:
            if task['label'] == '基礎驅蟲':
                task['priority'] = 3
        return sorted(tasks,key=lambda task:(task['priority'],task['task_id']))


    def as_task(t):
        result = dict(t)
        result['start_time'] = clock(t['start'])
        result['end_time'] = clock(t['start'] + t['quarters']) if t['start'] is not None else None
        result['hours'] = t['quarters'] / 4
        return result


    def windows(shift):
        if not shift['attending']:
            return []
        begin, end = slot(shift['shift_start']), slot(shift['shift_end'])
        available = []
        for lo, hi in legacy.shift_break_windows(shift):
            if begin < lo:
                available.append((begin, lo))
            begin = hi
        if begin < end:
            available.append((begin, end))
        return available


    def daily_limit(shift):
        return max(0, min(math.floor(shift['available_hours'] * 4), sum(hi-lo for lo,hi in windows(shift)))
                   - quarters(shift['scheduled_hours'])) if shift['attending'] else 0

    def shift_availability(workers, shifts, tasks, days):
        daily_used = defaultdict(int)
        for task in tasks:
            sid, day = task['staff_id'], task['day']
            if sid in workers and day in days and task['state'] != 'cancelled':
                daily_used[sid, day] += task['quarters']
        return {key: max(0, daily_limit(shifts[key]) - daily_used[key]) / 4
                for key in shifts if key[0] in workers}


    def placement(task):
        return (task['staff_id'], task['day'], task['start'])


    def fixed_task(task):
        return task['day'] is not None and (task['locked'] or task['state'] in {'done', 'in_progress'} or task['day'] < today().isoformat())


    def eligible(task, shift, day):
        return task['skill'] in shift['skills'] and (
            task['is_active'] or task['state'] == 'done' or day < today().isoformat())


    def solve(tasks, workers, shifts, days, priority_policy='coverage_first', time_limit=None, diagnostics=None, *, local_stability=False, frozen_pending=(), leave_start_floor=None):
        phase_started=time.monotonic()
        phases=[]
        accepted_solver_incumbent=None
        if diagnostics is not None:
            diagnostics['phases']=phases
        frozen_pending = set(frozen_pending)
        if frozen_pending and (not local_stability or
                not frozen_pending <= set(backlog_snapshot(tasks, placement))):
            raise HTTPException(409, '無法確認保留於待指派池的任務')
        invalid_durations=[t['task_id'] for t in tasks if t['state']!='cancelled'
                           and (type(t['quarters']) is not int or t['quarters']<=0)]
        if invalid_durations:
            raise HTTPException(409,'任務工時資料不正確：'+'、'.join(invalid_durations))
        orphan_fixed=[t['task_id'] for t in tasks if t['state']!='cancelled'
                      and (t['locked'] or t['state']=='in_progress') and any(v is None for v in placement(t))]
        if orphan_fixed:
            raise HTTPException(409,'固定任務已不可行：'+'、'.join(orphan_fixed))
        from ortools.sat.python import cp_model
        model = cp_model.CpModel()
        intervals, daily = defaultdict(list), defaultdict(list)
        choices = defaultdict(list)
        urgent, high, assigned_quarters, late, retained = [], [], [], [], []
        staff_moves, day_moves, start_offsets = [], [], []
        fixed_errors = []
        busy, day_used, date_used = defaultdict(set), defaultdict(int), defaultdict(int)
        completed_daily = defaultdict(int)
        seed_half = defaultdict(int)
        seed_person_half = defaultdict(int)
        half_load = defaultdict(list)
        rest_intervals = defaultdict(list)
        rest_penalties = []
        window_events = defaultdict(list)
        for task in tasks:
            if task['state'] == 'cancelled' or task['task_id'] in frozen_pending:
                continue
            tid, length = task['task_id'], task['quarters']
            if fixed_task(task):
                sid, day, start = placement(task)
                key = (sid, day)
                if key not in shifts or start is None:
                    fixed_errors.append(tid)
                    continue
                shift = shifts[key]
                if task['state'] != 'done' and day >= today().isoformat() and (
                    (task['state'] == 'pending' and not earliest_allows(task,day)) or
                    not eligible(task, shift, day) or
                    not any(lo <= start and start + length <= hi for lo, hi in windows(shift))
                ):
                    fixed_errors.append(tid)
                intervals[key].append(model.new_fixed_size_interval_var(start, length, f'fixed_{tid}'))
                daily[key].append(length)
                half = 0 if start < 46 else 1
                half_load[key, half].append(length)
                seed_half[day, half] += length
                seed_person_half[key, half] += length
                for lo, hi in windows(shift):
                    if lo <= start and start + length <= hi:
                        wk = (sid, day, lo, hi)
                        window_events[wk].append((1, start, length))
                        rest_intervals[wk].append(model.new_fixed_size_interval_var(start, length, f'rest_fixed_{tid}'))
                        break
                if not busy[key].isdisjoint(range(start,start+length)):
                    fixed_errors.append(tid)
                busy[key].update(range(start,start+length))
                day_used[key] += length
                date_used[day] += length
                if task['state']=='done' or day < today().isoformat():
                    completed_daily[key] += length
                continue
            if not task['is_active'] or task['state'] in INACTIVE or task['state'] == 'in_progress':
                continue
            for (sid, day), shift in shifts.items():
                if day < today().isoformat() or not earliest_allows(task,day) or not eligible(task, shift, day) or length > daily_limit(shift):
                    continue
                if leave_start_floor is not None and task['due'] and day > task['due']:
                    continue
                for lo, hi in windows(shift):
                    if leave_start_floor is not None and day == leave_start_floor[0]:
                        lo=max(lo,leave_start_floor[1])
                    if hi - lo < length:
                        continue
                    use = model.new_bool_var(f'use_{tid}_{sid}_{day}_{lo}')
                    start = model.new_int_var(lo, hi-length, f'start_{tid}_{sid}_{day}_{lo}')
                    intervals[sid, day].append(model.new_optional_fixed_size_interval_var(start, length, use, f'work_{tid}_{sid}_{day}_{lo}'))
                    daily[sid, day].append(length * use)
                    half_load[(sid, day), 0 if lo < 46 else 1].append(length * use)
                    wk = (sid, day, lo, hi)
                    window_events[wk].append((use, start, length))
                    buffered = model.new_bool_var(f'buffer_{tid}_{sid}_{day}_{lo}')
                    plain = model.new_bool_var(f'plain_{tid}_{sid}_{day}_{lo}')
                    model.add(buffered + plain == use)
                    rest_intervals[wk].append(model.new_optional_fixed_size_interval_var(start, length + 1, buffered, f'buffered_{tid}_{sid}_{day}_{lo}'))
                    rest_intervals[wk].append(model.new_optional_fixed_size_interval_var(start, length, plain, f'plain_interval_{tid}_{sid}_{day}_{lo}'))
                    rest_penalties.append(plain)
                    assigned_quarters.append(length * use)
                    choices[tid].append((use, sid, day, start, lo, hi))
                    if task['priority'] == 0:
                        urgent.append(use)
                    elif task['priority'] == 1:
                        high.append(use)
                    if task['due'] and day > task['due']:
                        late.append(use)
                    if (sid, day) == (task['staff_id'], task['day']) and task['start'] is not None:
                        same = model.new_bool_var(f'keep_{tid}_{sid}_{day}_{lo}')
                        model.add(same <= use)
                        model.add(start == task['start']).only_enforce_if(same)
                        retained.append(same)
                    if local_stability and all(v is not None for v in placement(task)):
                        if sid != task['staff_id']:
                            staff_moves.append(use)
                        if day != task['day']:
                            day_moves.append(use)
                        day_delta = (date.fromisoformat(day)-date.fromisoformat(task['day'])).days*96
                        origin = task['start'] - day_delta
                        absolute = model.new_int_var(0, max(abs(lo-origin),abs(hi-length-origin)),
                                                     f'offset_{tid}_{sid}_{day}_{lo}')
                        model.add_abs_equality(absolute, start-origin)
                        used_offset = model.new_int_var(0, max(abs(lo-origin),abs(hi-length-origin)),
                                                        f'used_offset_{tid}_{sid}_{day}_{lo}')
                        model.add(used_offset==absolute).only_enforce_if(use)
                        model.add(used_offset==0).only_enforce_if(use.Not())
                        start_offsets.append(used_offset)
            assigned = sum(choice[0] for choice in choices[tid])
            model.add(assigned <= 1 if leave_start_floor is None else assigned == 1)
        if fixed_errors:
            raise HTTPException(409, '固定任務已不可行：' + '、'.join(fixed_errors))
        for key, items in intervals.items():
            model.add_no_overlap(items)
            model.add(sum(daily[key]) <= max(daily_limit(shifts[key]),completed_daily[key]))
        if leave_start_floor is not None:
            # The preferred leave pass could not place this batch. Ask the
            # existing model for a complete assignment, preferring earlier
            # distinct AM/PM periods without relaxing any hard constraint.
            _configure_leave_fallback_preference(model, choices, days, workers)
            solver=cp_model.CpSolver()
            solver.parameters.num_search_workers=1
            solver.parameters.max_deterministic_time=1.0
            status=solver.solve(model)
            if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):
                return {}, solver.status_name(status)
            return {tid:(sid,day,solver.value(start)) for tid,options in choices.items()
                    for use,sid,day,start,_,_ in options if solver.boolean_value(use)},solver.status_name(status)
        working_days = [day for day in days if day >= today().isoformat()
                        and any(daily_limit(shifts[sid, day]) for sid in workers)]
        bound = sum(t['quarters'] for t in tasks)
        day_loads = [sum(sum(daily[sid, day]) for sid in workers) for day in working_days]
        spread = []
        for day, load in zip(working_days, day_loads):
            delta = model.new_int_var(0, bound * len(working_days), f'load_deviation_{day}')
            model.add_abs_equality(delta, len(working_days)*load - sum(day_loads))
            spread.append(delta)
        balance = sum(spread)
        if len(day_loads)>1:
            busiest = model.new_int_var(0,bound,'busiest_day')
            quietest = model.new_int_var(0,bound,'quietest_day')
            model.add_max_equality(busiest,day_loads)
            model.add_min_equality(quietest,day_loads)
            balance += (bound * len(day_loads)**2 + 1) * (busiest-quietest)
        # Soft objectives: preserve assignment coverage and existing hard constraints.
        half_deviations = []
        for (sid, day), shift in shifts.items():
            if day < today().isoformat():
                continue
            available = windows(shift)
            if not any(lo < 46 for lo, hi in available) or not any(lo >= 46 for lo, hi in available):
                continue
            delta = model.new_int_var(0, bound, f'half_delta_{sid}_{day}')
            model.add_abs_equality(delta, sum(half_load[(sid, day), 0]) - sum(half_load[(sid, day), 1]))
            half_deviations.append(delta)
        # Daily total balance is the primary distribution objective, not a feasibility cutoff.
        daily_half_deviations = []
        for day in working_days:
            am = sum(sum(half_load[(sid, day), 0]) for sid in workers)
            pm = sum(sum(half_load[(sid, day), 1]) for sid in workers)
            delta = model.new_int_var(0, bound, f'daily_half_delta_{day}')
            model.add_abs_equality(delta, am - pm)
            daily_half_deviations.append(delta)
        worst_daily_half = model.new_int_var(0, bound, 'worst_daily_half_delta')
        model.add_max_equality(worst_daily_half, daily_half_deviations or [0])
        # First minimize the worst individual daily AM/PM imbalance, then the total.
        worst_half = model.new_int_var(0, bound, 'worst_half_delta')
        model.add_max_equality(worst_half, half_deviations or [0])
        gap_deviations = []
        for wk, events in window_events.items():
            sid, day, lo, hi = wk
            model.add_no_overlap(rest_intervals[wk])
            starts, ends, uses, lengths = [], [], [], []
            for i, (use, start, length) in enumerate(events):
                a = model.new_int_var(lo, hi, f'gap_start_{wk}_{i}')
                b = model.new_int_var(lo, hi, f'gap_end_{wk}_{i}')
                if isinstance(use, int):
                    model.add(a == start)
                    model.add(b == start + length)
                else:
                    model.add(a == start).only_enforce_if(use)
                    model.add(b == start + length).only_enforce_if(use)
                    model.add(a == hi).only_enforce_if(use.Not())
                    model.add(b == lo).only_enforce_if(use.Not())
                starts.append(a)
                ends.append(b)
                uses.append(use)
                lengths.append(length * use)
            first = model.new_int_var(lo, hi, f'gap_first_{wk}')
            last = model.new_int_var(lo, hi, f'gap_last_{wk}')
            model.add_min_equality(first, starts)
            model.add_max_equality(last, ends)
            span = model.new_int_var(0, hi-lo, f'gap_span_{wk}')
            model.add_max_equality(span, [last-first, 0])
            count_minus_one = model.new_int_var(0, len(events), f'gap_count_{wk}')
            model.add_max_equality(count_minus_one, [sum(uses)-1, 0])
            deviation = model.new_int_var(0, hi-lo+len(events), f'gap_deviation_{wk}')
            model.add_abs_equality(deviation, span-sum(lengths)-count_minus_one)
            gap_deviations.append(deviation)
        # A validated greedy schedule is also a safe incumbent if CP-SAT times out.
        for key, used in day_used.items():
            if used > max(daily_limit(shifts[key]), completed_daily[key]):
                raise HTTPException(409, '固定任務超出每日工時上限')
        seed = {}
        for task in tasks:
            tid, length = task['task_id'], task['quarters']
            options = choices[tid]
            options.sort(key=lambda option:(bool(task['due'] and option[2]>task['due']),
                                            abs(seed_half[option[2], 0] - seed_half[option[2], 1] + (length if option[4] < 46 else -length)) - abs(seed_half[option[2], 0] - seed_half[option[2], 1]),
                                            date_used[option[2]],
                                            abs(seed_person_half[(option[1],option[2]), 0] - seed_person_half[(option[1],option[2]), 1] + (length if option[4] < 46 else -length)),
                                            day_used[option[1],option[2]],
                                            (option[1],option[2])!=(task['staff_id'],task['day']),
                                            option[2],option[1]))
            assigned = False
            for use,sid,day,var,lo,hi in options:
                key = sid, day
                start = lo
                selected = False
                if not assigned and day_used[key]+length<=daily_limit(shifts[key]):
                    previous = task['start'] if (sid,day)==placement(task)[:2] else None
                    candidates = list(range(lo,hi-length+1))
                    if previous in candidates:
                        candidates.remove(previous)
                        candidates.insert(0,previous)
                    for tick in candidates:
                        if busy[key].isdisjoint(range(tick,tick+length)):
                            start = tick
                            selected = assigned = True
                            busy[key].update(range(tick,tick+length))
                            day_used[key] += length
                            date_used[day] += length
                            half = 0 if tick < 46 else 1
                            seed_half[day, half] += length
                            seed_person_half[key, half] += length
                            seed[tid] = (sid, day, tick)
                            break
                model.add_hint(use,int(selected))
                model.add_hint(var,start)

        solver = cp_model.CpSolver()
        phase_seconds = max(0.01, float(os.environ.get('SHELTER_SOLVER_PHASE_SECONDS','6')))
        solver.parameters.num_search_workers = 4
        best = seed.copy()
        status_name = 'FEASIBLE'
        proved_optimal = True
        # The existing weekly coverage policy has an explicit regression contract.
        # Urgent-first is opt-in until the conflicting business policy is resolved.
        primary = [-sum(assigned_quarters), -sum(urgent), -sum(high), sum(late),
                   worst_daily_half, sum(daily_half_deviations)]
        if priority_policy == 'urgent_first':
            primary[0], primary[1] = primary[1], primary[0]
        primary_names=['negative_assigned_quarters','negative_urgent_count','negative_high_count',
                       'late_count','worst_daily_half_deviation','total_daily_half_deviation']
        if priority_policy == 'urgent_first':
            primary_names[0],primary_names[1]=primary_names[1],primary_names[0]
        daily_terms=primary[4:]
        daily_names=primary_names[4:]
        if local_stability:
            primary=primary[:4]+[-sum(retained)]
            primary_names=primary_names[:4]+['negative_retained']
        primary_terms=list(primary)
        first_primary_index = next((i for i, term in enumerate(primary)
                                    if not isinstance(term, int)), None)
        # Keep the original global ordering. Local mode places retention before
        # distribution objectives, after the existing four care components.
        radix = max(2, bound + 1, len(tasks) + 1)
        power=len(primary)-1
        option_count = sum(len(options) for options in choices.values())
        combined = radix**power * max(1, option_count) * max(1, bound) < 2**60
        if combined:
            primary = [sum(term * radix**(power-i) for i, term in enumerate(primary))]
        soft_names=['worst_person_half_deviation','total_person_half_deviation',
                    'rest_penalty','gap_deviation','daily_load_balance','negative_retained']
        soft_terms=[worst_half, sum(half_deviations), sum(rest_penalties),
                    sum(gap_deviations), balance, -sum(retained)]
        if local_stability:
            soft_names=['staff_changed','date_changed','absolute_offset_quarters']+daily_names+soft_names[:-1]
            soft_terms=[sum(staff_moves),sum(day_moves),sum(start_offsets)]+daily_terms+soft_terms[:-1]
        objective_names=(['mixed_radix_primary'] if combined else primary_names)+soft_names
        named_objectives=[(name,term) for name,term in zip(objective_names,primary+soft_terms)
                          if not isinstance(term,int)] or [('constant',model.new_constant(0))]
        objectives=[term for _,term in named_objectives]
        deadline = time.monotonic() + max(0.01, float(os.environ.get(
            'SHELTER_SOLVER_TOTAL_SECONDS', str(phase_seconds * (len(objectives) + (5 if combined else 0))))))
        if time_limit is not None:
            deadline=min(deadline,(phase_started if local_stability else time.monotonic())+max(0.01,time_limit))
        for phase_index, objective in enumerate(objectives,1):
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                status_name = 'FEASIBLE'
                break
            solver.parameters.max_time_in_seconds = min(phase_seconds * (6 if combined and objective is objectives[0] else 1), remaining)
            model.minimize(objective)
            phase_start=time.monotonic()
            status = solver.solve(model)
            phase={'index':phase_index,'objective_name':named_objectives[phase_index-1][0],
                   'status':solver.status_name(status),
                   'elapsed_ms':round((time.monotonic()-phase_start)*1000,2),
                   'objective_value':None,'best_bound':None,'accepted':False,
                   'primary_vector':None,'soft_vector':None,'scalar_gap':None}
            if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
                phase['objective_value']=solver.value(objective)
                # OR-Tools bound is a double, not an exact large-integer certificate.
                phase['best_bound']=solver.best_objective_bound
                if diagnostics is not None:
                    def values(terms):
                        return [term if isinstance(term,int) else solver.value(term) for term in terms]
                    phase['primary_vector']=values(primary_terms)
                    phase['soft_vector']=values(soft_terms)
                    value,bound_value=phase['objective_value'],phase['best_bound']
                    # Float precision limits and lexicographic encoding make
                    # a relative mixed-radix gap misleading. Only report a
                    # scalar gap for a representable single objective.
                    if (phase['objective_name']!='mixed_radix_primary'
                            and math.isfinite(bound_value)
                            and max(abs(value),abs(bound_value))<=2**53):
                        gap=max(0.0,value-bound_value)
                        phase['scalar_gap']={'absolute':gap,'relative':gap/max(1,abs(value)),
                                             'precision':'floating_bound'}
            phases.append(phase)
            if status == cp_model.INFEASIBLE:
                raise HTTPException(409, '無法同時滿足固定任務、班表、休息及工時上限')
            if status == cp_model.MODEL_INVALID:
                raise HTTPException(500, '派工模型設定錯誤')
            if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
                # No new incumbent: keep the last valid schedule, never read UNKNOWN values.
                status_name = 'FEASIBLE'
                break
            proved_optimal = proved_optimal and status == cp_model.OPTIMAL
            status_name = 'OPTIMAL' if proved_optimal else 'FEASIBLE'
            candidate = {tid: (sid,day,solver.value(start)) for tid,options in choices.items()
                         for use,sid,day,start,_,_ in options if solver.boolean_value(use)}
            # Preserve the best incumbent for the first actual objective, including
            # the split-objective path when the mixed-radix expression is too large.
            if objective is objectives[0]:
                lengths = {t['task_id']: t['quarters'] for t in tasks}
                def primary_score(plan):
                    by_day = defaultdict(int)
                    for task in tasks:
                        tid = task['task_id']
                        if fixed_task(task) and task['state'] != 'cancelled':
                            sid, day, start = placement(task)
                        elif tid in plan:
                            sid, day, start = plan[tid]
                        else:
                            continue
                        if start is not None:
                            by_day[day] += task['quarters'] * (1 if start < 46 else -1)
                    differences = [abs(by_day[day]) for day in working_days]
                    selected = [task for task in tasks if task['task_id'] in plan]
                    score = (-sum(lengths[t] for t in plan),
                             -sum(t['priority'] == 0 for t in selected),
                             -sum(t['priority'] == 1 for t in selected),
                             sum(bool(t['due'] and plan[t['task_id']][1] > t['due']) for t in selected),
                             max(differences, default=0), sum(differences))
                    if local_stability:
                        score=(*score[:4],-sum(placement(t)==plan[t['task_id']] for t in selected))
                    return (score[1], score[0], *score[2:]) if priority_policy == 'urgent_first' else score
                candidate_score, best_score = primary_score(candidate), primary_score(best)
                if (candidate_score > best_score if combined else
                        first_primary_index is not None and
                        candidate_score[first_primary_index] > best_score[first_primary_index]):
                    status_name = 'FEASIBLE'
                    break
            best = candidate
            phase['accepted']=True
            if diagnostics is not None:
                accepted_solver_incumbent={'phase_index':phase_index,
                                           'primary_vector':phase['primary_vector'],
                                           'soft_vector':phase['soft_vector']}
            model.add(objective == solver.value(objective))
            model.clear_hints()
            for options in choices.values():
                for use,_,_,start,_,_ in options:
                    model.add_hint(use,solver.value(use))
                    model.add_hint(start,solver.value(start))
        changes = []
        for task in tasks:
            if (fixed_task(task) or task['state'] in INACTIVE or task['state'] == 'in_progress'
                    or task['task_id'] in frozen_pending):
                continue
            tid = task['task_id']
            candidates = choices[tid]
            after = best.get(tid,(None,None,None))
            reason = None
            if after[0] is None:
                if not task['is_active']:
                    reason = '動物已離所'
                elif not candidates:
                    reason = '無符合技能、班表與日期的員工'
                elif status_name == 'FEASIBLE':
                    reason = '目前可行方案未安排，尚未證明最佳'
                else:
                    reason = '依任務優先級與班表工時限制保留在任務池'
            if placement(task) != after or task['reason'] != reason:
                previous = shifts.get((task['staff_id'], task['day']))
                adjustment = reason or ('原員工該日不出勤' if previous and not previous['attending'] else
                    '依技能、班表、任務期限與工作量重新配置' if task['staff_id'] else '依技能、班表與任務期限指派')
                changes.append({'task_id': tid, 'animal_name': task['animal_name'], 'label': task['label'],
                                'before': placement(task), 'after': after, 'reason': reason,
                                'adjustment_reason': adjustment})
        if diagnostics is not None:
            diagnostics.update({'elapsed_ms':round((time.monotonic()-phase_started)*1000,2),
                                'primary_encoding':'mixed_radix' if combined else 'sequential',
                                'radix':radix if combined else None,
                                'primary_components':primary_names,'soft_components':soft_names,
                                'objective_scope':'solver_model_not_all_pending_metrics',
                                'accepted_solver_incumbent':accepted_solver_incumbent,
                                'incumbent_source':'solver' if accepted_solver_incumbent is not None else 'greedy_seed',
                                'status':status_name,'planned_phase_count':len(objectives),
                                'all_phases_proved':status_name=='OPTIMAL' and len(phases)==len(objectives) and all(p['accepted'] and p['status']=='OPTIMAL' for p in phases)})
        return changes, status_name


    def schedule_quality(tasks, changes, days, workers, shifts, priority_policy):
        """Observable final schedule metrics; not a certificate of global optimality.

        Denominator: active pending work in the selected window, including valid
        fixed pending work. Historical/completed/cancelled tasks are excluded
        from coverage. Placement movement excludes initially unassigned tasks.
        """
        after={c['task_id']:tuple(c['after']) for c in changes}
        pending=[t for t in tasks if t['is_active'] and t['state']=='pending'
                 and (not t['day'] or t['day']>=today().isoformat())]
        groups={str(priority):{'total':0,'assigned':0,'unassigned':0,'late':0} for priority in range(5)}
        assigned_quarters=late=assigned=previous=changed=staff_changed=date_changed=start_changed=0
        offsets=[]
        unassigned_urgent=[]
        for task in pending:
            before=placement(task)
            final=after.get(task['task_id'],before)
            group=groups[str(task['priority'])]
            group['total']+=1
            if final[0] is not None and final[1] is not None and final[2] is not None:
                group['assigned']+=1
                assigned+=1
                assigned_quarters+=task['quarters']
                is_late=bool(task['due'] and final[1]>task['due'])
                group['late']+=int(is_late)
                late+=int(is_late)
            else:
                group['unassigned']+=1
                if task['priority']==0:
                    unassigned_urgent.append(task['task_id'])
            if all(x is not None for x in before):
                previous+=1
                changed+=int(before!=final)
                staff_changed+=int(before[0]!=final[0])
                date_changed+=int(before[1]!=final[1])
                start_changed+=int(before[2]!=final[2])
                if all(x is not None for x in final):
                    offsets.append(abs((date.fromisoformat(final[1])-date.fromisoformat(before[1])).days*96+final[2]-before[2]))
        # Actual all-pending coverage vector, not the model's movable-only vector.
        coverage=[-assigned_quarters,-groups['0']['assigned'],-groups['1']['assigned'],late]
        if priority_policy=='urgent_first':
            coverage[0],coverage[1]=coverage[1],coverage[0]
        return {'scope':'active_pending_selected_window','priority_policy':priority_policy,
                'priority_counts':groups,'assigned_quarters':assigned_quarters,
                'assigned_count':assigned,'pending_count':len(pending),'late_assigned_count':late,
                'unassigned_urgent_task_ids':unassigned_urgent,
                'observable_primary_vector':coverage,'original_placement_count':previous,
                'changed_placement_count':changed,'change_rate':changed/previous if previous else None,
                'staff_changed_count':staff_changed,'date_changed_count':date_changed,'start_changed_count':start_changed,
                'mean_absolute_start_offset_quarters':sum(offsets)/len(offsets) if offsets else None,
                'offset_denominator':len(offsets)}


    def revision(db):
        digest = hashlib.sha256()
        for table in ('animals', 'staff', 'staff_daily_shifts', 'staff_daily_leave', 'profiles', 'weekly_tasks',
                      'weekly_reports', 'weekly_issues', 'weekly_events', 'task_overrides', 'generated_tasks', 'vaccination_records',
                      'deworming_events', 'assignment_snapshot'):
            from resource_revision import update_rows_digest
            update_rows_digest(digest,db.execute(f'SELECT * FROM {table} ORDER BY rowid'))
        digest.update(today().isoformat().encode())
        return digest.hexdigest()


    def staff_identity(db, request):
        uid = request.state.user_id
        if uid == 1:
            return None
        record = db.execute('SELECT s.id FROM weekly_staff_accounts a JOIN staff s ON s.id=a.staff_id WHERE a.user_id=? AND s.profile_id=1', (uid,)).fetchone()
        if not record:
            raise HTTPException(403, '目前帳號未連結員工')
        return record['id']


    @router.get('/overview')
    def overview(request: Request):
        if request.state.user_id != 1:
            raise HTTPException(403, '僅管理者可查看全所資源')
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            migrate(db)
            current = today().isoformat()
            days = week_days(today(), rolling=True)
            populate(db, days)
            profile = db.execute('SELECT * FROM profiles WHERE id=1').fetchone()
            if not profile:
                raise HTTPException(404, '找不到收容所設定')
            active = rows(db, 'SELECT * FROM animals WHERE is_active=1')
            food,care = legacy.resource_totals(active,profile['food_rate'],profile['care_minutes'])
            workers,shifts = shifts_for(db,days)
            tasks = tasks_for(db,days)
            pending = [t for t in tasks if t['is_active'] and t['state'] in ('pending','in_progress')
                       and (t['day']==current or (t['day'] is None and t['earliest']<=current))]
            available = shift_availability(workers, shifts, tasks, days)
            issues = db.execute("""SELECT COUNT(*) FROM weekly_issues i JOIN animals a ON a.id=i.animal_id
                                    WHERE i.resolved_at IS NULL AND a.is_active=1""").fetchone()[0]
            _, schedule_status = event_state(db, days[0])
        return {'date':current,'current_count':len(active),'capacity':profile['capacity'],
                'remaining_capacity':max(0,profile['capacity']-len(active)),
                'daily_food_kg':round(food,2),'daily_care_hours':round(care,2),
                'available_hours':sum(available[sid,current] for sid in workers),'pending_tasks':len(pending),
                'urgent_tasks':sum(t['priority']<=1 for t in pending),'open_issues':issues,
                'schedule_status':schedule_status}

    @router.get('/health-tasks')
    def health_tasks(request: Request):
        if request.state.user_id!=1:
            raise HTTPException(403,'僅管理者可查看全所健康行政任務')
        with legacy.lock,legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            migrate(db)
            populate(db,week_days(today(),rolling=True))
            marks=','.join('?' for _ in care.RULES)
            result=[]
            for t in db.execute(f"""SELECT t.*,a.name AS animal_name,r.result,r.reported_at,r.note AS report_note
                FROM weekly_tasks t JOIN animals a ON a.id=t.animal_id
                LEFT JOIN weekly_reports r ON r.task_id=t.task_id
                WHERE a.is_active=1 AND t.label IN ({marks}) AND t.state!='cancelled'
                AND NOT EXISTS (SELECT 1 FROM weekly_tasks c WHERE c.task_id='carry:'||t.task_id)
                ORDER BY COALESCE(t.due,t.earliest),t.priority,t.animal_id""",tuple(care.RULES)):
                category,skill,hours,serious=legacy.TASK_CATALOG[t['label']]
                result.append(dict(id=t['task_id'],animal_id=t['animal_id'],animal_name=t['animal_name'],
                    label=t['label'],category=category,skill=skill,hours=t['quarters']/4,serious=serious,
                    state='done' if t['state']=='done' else 'pending',due_date=t['due'] or t['earliest'],
                    priority=t['priority'],completed_at=t['reported_at'],result=t['result'],note=t['report_note'] or t['note']))
            return result

    @router.get('/week')
    def get_week(week: date, request: Request, rolling: bool = False):
        days = week_days(week, rolling)
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            migrate(db)
            sid = staff_identity(db, request)
            if sid is None:
                populate(db, days)
            workers, shifts = shifts_for(db, days)
            tasks = tasks_for(db, days)
            reports = {r['task_id']: r for r in rows(db, 'SELECT * FROM weekly_reports')}
            if sid is not None:
                tasks = [task for task in tasks if task['staff_id'] == sid]
                workers = {key: value for key, value in workers.items() if key == sid}
            available = shift_availability(workers, shifts, tasks, days)
            event_id, schedule_status = event_state(db, days[0]) if sid is None else (0, None)
            leave_revision = revision(db) if sid is None else None
            placeholders = ','.join('?' for _ in schedule_catalog)
            overdue = rows(db, f"""SELECT t.task_id,t.label,t.due,t.day,a.name AS animal_name
                FROM weekly_tasks t JOIN animals a ON a.id=t.animal_id
                WHERE t.label IN ({placeholders}) AND t.state IN ('pending','in_progress') AND COALESCE(t.due,t.day)<?
                AND (? IS NULL OR t.staff_id=?) ORDER BY COALESCE(t.due,t.day),t.task_id LIMIT 100""",
                (*schedule_catalog,today().isoformat(),sid,sid)) if days[-1] >= today().isoformat() else []
            photos = defaultdict(list)
            for image in rows(db, 'SELECT task_id,photo_id FROM task_photos'):
                photos[image['task_id']].append(image['photo_id'])
            issues = {r['task_id']: r for r in rows(db, 'SELECT * FROM weekly_issues')}
            new_tasks = {r[0] for r in db.execute('SELECT task_id FROM weekly_new_tasks')}
            derived = {(r['animal_id'], r['label']) for r in db.execute("""SELECT g.animal_id,g.label
                FROM generated_tasks g JOIN task_metadata m ON m.task_id=g.task_id WHERE m.source='employee_report'""")}
            result = []
            for task in tasks:
                tid = task['task_id']
                origin = tid
                while origin.startswith('carry:'):
                    origin = origin.removeprefix('carry:')
                generated = origin.startswith(('health-event:', 'followup:'))
                item = {**as_task(task), 'report': reports.get(tid), 'is_new': tid in new_tasks or generated,
                        'is_derived': generated or (task['animal_id'],task['label']) in derived,
                        'photos': photos[tid], 'issue': issues.get(tid)}
                item['care_revision'] = db.execute('SELECT COALESCE(MAX(id),0) FROM weekly_events WHERE animal_id=?',(task['animal_id'],)).fetchone()[0]
                if item['report']:
                    item['withdrawal'] = {'allowed':False,'can_correct':False,'can_request':False,
                        'requires_review':True,'reason':'已完成任務不可收回，請使用異常回報'}
                # Display colours only; solver priorities remain unchanged.
                colours = care.DISPLAY_PRIORITIES
                if item['label'] in colours:
                    item['display_priority'] = colours[item['label']]
                elif item['is_derived']:
                    item['display_priority'] = 3
                result.append(item)
            if sid is not None:
                for item in result:
                    item['summary'] = {
                        'animal_summary': f"{item['animal_name']} · 健康登錄：{item['health_status']}",
                        'known_issues': ['有待處理的照護異常。'] if item['issue'] and not item['issue']['resolved_at'] else [],
                        'observations': [f"本次任務：{item['label']}"], 'unconfirmed': [],
                        'mode': 'rule_based', 'fallback_reason': None,
                        'source_record_ids': [f"task:{item['task_id']}"],
                    }
        return {'days': days, 'event_id':event_id, 'schedule_status':schedule_status, 'leave_revision':leave_revision, 'overdue':overdue, 'workers': list(workers.values()),
                'shifts': [{**shift, 'day': day, 'assignable_hours': available[key, day],
                            'daily_capacity_hours':daily_limit(shift)/4,
                            'break_windows':[(clock(lo),clock(hi)) for lo,hi in legacy.shift_break_windows(shift)]}
                           for (key, day), shift in shifts.items() if key in workers],
                    'tasks': result}

    @router.get('/animals/{animal_id}/dependency-graph')
    def dependency_graph(animal_id: int, request: Request, edge_type: str | None = None,
                         node_id: str | None = None, direction: Literal['upstream','downstream'] = 'downstream',
                         depth: int = 1):
        if request.state.user_id != 1:
            raise HTTPException(403,'此操作僅管理者可執行')
        with legacy.connect() as db:
            db.execute('PRAGMA query_only=ON')
            db.execute('BEGIN')
            if not db.execute('SELECT 1 FROM animals WHERE id=?',(animal_id,)).fetchone():
                raise HTTPException(404,'找不到動物')
            result=current_projection(db,animal_id)
            if not 1<=depth<=8:
                raise HTTPException(422,'查詢深度須為 1 至 8')
            if node_id is not None:
                try:
                    return scoped_walk(result,node_id,direction,edge_type,depth)
                except ValueError as exc:
                    raise HTTPException(404,'找不到可查詢的圖節點') from exc
            if edge_type is not None:
                result['edges']=[e for e in result['edges'] if e['edge_type']==edge_type]
            return result


    @router.post('/tasks/{task_id}/summary')
    def task_summary(task_id: str, request: Request):
        from care_summary import summary
        with legacy.connect() as db:
            sid = staff_identity(db, request)
            task = db.execute('SELECT * FROM weekly_tasks WHERE task_id=?', (task_id,)).fetchone()
            if not task or (sid is not None and task['staff_id'] != sid):
                raise HTTPException(404, '找不到可查看的任務')
        return summary(legacy.connect, dict(task), allow_ai=task['state'] in ('pending', 'in_progress'))


    def impact_days(db, staff_id=None):
        """Seven days plus existing actionable future assignments, not historical work."""
        present=today().isoformat()
        args=[present]
        where="day>=? AND staff_id IS NOT NULL AND state IN ('pending','in_progress')"
        if staff_id is not None:
            where+=" AND staff_id=?"
            args.append(staff_id)
        extra=[r['day'] for r in db.execute('SELECT DISTINCT day FROM weekly_tasks WHERE '+where,args)]
        # Malformed data is an unknown analysis, not a silently skipped conflict.
        try:
            if any(date.fromisoformat(d).isoformat()!=d for d in extra):
                raise ValueError('noncanonical day')
        except (TypeError,ValueError):
            raise HTTPException(409,'存在無法核對的任務日期，請先檢查資料') from None
        return sorted(set(week_days(today(),rolling=True))|set(extra))

    def resource_impact(db,days,*,staff_id=None,proposed_staff=None,proposed_shift=None,include_candidates=True):
        """Recompute the resource projection in one read snapshot; no solver or writer."""
        started=time.monotonic()
        workers,shifts=shifts_for(db,days)
        if proposed_staff is not None:
            workers[staff_id]=proposed_staff
            overrides={r['day']:r for r in rows(db,'SELECT * FROM staff_daily_shifts WHERE staff_id=? AND day BETWEEN ? AND ?',
                                                (staff_id,days[0],days[-1]))}
            for d in days:
                shifts[staff_id,d]={**proposed_staff,**overrides.get(d,{}),
                                    "leave":shifts.get((staff_id,d),{}).get("leave",staff_leave.empty_leave())}
        if proposed_shift is not None:
            shifts[staff_id,days[0]]={**shifts[staff_id,days[0]],**proposed_shift}
        tasks=tasks_for(db,days)
        day_set=set(days)
        by_shift=defaultdict(list)
        for t in tasks:
            if t['day'] in day_set and t['staff_id'] is not None and t['state']!='cancelled':
                by_shift[t['staff_id'],t['day']].append(t)
        daily=[]
        affected=[]
        keys=set(shifts)|set(by_shift)
        for sid,d in sorted(keys):
            if staff_id is not None and sid!=staff_id:
                continue
            shift=shifts.get((sid,d))
            assigned=by_shift[sid,d]
            occupied=sum(t['quarters'] for t in assigned)
            capacity=daily_limit(shift) if shift is not None else None
            remaining=max(0,capacity-occupied) if capacity is not None else None
            shortage=max(0,occupied-capacity) if capacity is not None else None
            worker_name=workers[sid]['name'] if sid in workers else None
            daily.append({'staff_id':sid,'staff_name':worker_name,'day':d,'capacity_quarters':capacity,
                          'occupied_quarters':occupied,'remaining_quarters':remaining,'over_capacity_quarters':shortage,
                          'completed_quarters':sum(t['quarters'] for t in assigned if t['state']=='done'),
                          'in_progress_quarters':sum(t['quarters'] for t in assigned if t['state']=='in_progress')})
            for t in assigned:
                if t['state'] not in ('pending','in_progress'):
                    continue
                rules=[]
                start=t['start']
                end=start+t['quarters'] if start is not None else None
                if shift is None:
                    rules.append('SCHEDULE.MISSING_STAFF')
                else:
                    if t['skill'] not in shift['skills']:
                        rules.append('SCHEDULE.SKILL')
                    if not shift['attending']:
                        rules.append('SCHEDULE.ATTENDANCE')
                    if start is None or start<slot(shift['shift_start']) or end>slot(shift['shift_end']):
                        rules.append('SCHEDULE.SHIFT')
                    if start is not None and any(start<hi and end>lo for lo,hi in legacy.shift_break_windows(shift,include_leave=False)):
                        rules.append('SCHEDULE.BREAK')
                    if start is not None and staff_leave.overlaps(shift,start,end,slot):
                        rules.append('SCHEDULE.LEAVE')
                    if not t['is_active']:
                        rules.append('SCHEDULE.ELIGIBILITY')
                if t['state']=='pending' and not earliest_allows(t,d):
                    rules.append('SCHEDULE.EARLIEST')
                if assignment_conflicts(t['task_id'],sid,d,start,t['quarters'],assigned):
                    rules.append('SCHEDULE.OVERLAP')
                # A capacity deficit is a shared resource problem; each unfinished
                # task is related, not independently required to be removed.
                if shortage:
                    rules.append('SCHEDULE.DAILY_CAPACITY')
                if rules:
                    affected.append({'task_id':t['task_id'],'animal_id':t['animal_id'],'animal_name':t['animal_name'],
                        'label':t['label'],'skill':t['skill'],'quarters':t['quarters'],'staff_id':sid,'staff_name':worker_name,
                        'day':d,'start_time':clock(start),'end_time':clock(end),'state':t['state'],
                        'locked':bool(t['locked']),'fixed':fixed_task(t),'rule_ids':rules})
        candidates=[]
        candidate_checks=0
        opportunity_days=[d for d in days if d<=(today()+timedelta(days=6)).isoformat()]
        # An exact future daily shift preview also evaluates its one selected date.
        if len(days)==1:
            opportunity_days=days
        if include_candidates:
            # Precompute the largest legal free interval and remaining capacity
            # once for each staff/day. Avoid rescanning placements per candidate.
            free={}
            for sid in workers:
                if staff_id is not None and sid!=staff_id:
                    continue
                for d in opportunity_days:
                    shift=shifts[sid,d]
                    assigned=by_shift[sid,d]
                    remaining=max(0,daily_limit(shift)-sum(a['quarters'] for a in assigned))
                    # Incomplete occupied intervals still reserve their duration,
                    # but cannot certify that a new placement has a free slot.
                    unknown_time=any(a['start'] is None or a['quarters']<=0 or
                                     a['start']<0 or a['start']+a['quarters']>96 for a in assigned)
                    occupied_intervals=sorted((a['start'],a['start']+a['quarters']) for a in assigned if a['start'] is not None)
                    longest=0
                    for lo,hi in windows(shift):
                        cursor=lo
                        for a,b in occupied_intervals:
                            if a>=hi:
                                break
                            if b<=cursor:
                                continue
                            longest=max(longest,min(a,hi)-cursor)
                            cursor=max(cursor,b)
                        longest=max(longest,hi-cursor)
                    free[sid,d]=(remaining,None if unknown_time else longest)
            for t in tasks:
                if t['state']!='pending' or not t['is_active'] or t['staff_id'] is not None or t['day'] is not None:
                    continue
                # The all-staff reminder checks urgent work; an employee preview
                # also shows ordinary candidate work. Neither invokes CP-SAT.
                if not opportunity_days or t['earliest']>opportunity_days[-1] or (staff_id is None and t['priority']!=0):
                    continue
                options=[]
                for sid,w in workers.items():
                    if staff_id is not None and sid!=staff_id:
                        continue
                    qualified=t['skill'] in w['skills']
                    max_remaining=None
                    compatible=[]
                    unknown_days=[]
                    for d in opportunity_days:
                        if not earliest_allows(t,d) or (t['due'] and d>t['due']):
                            continue
                        candidate_checks+=1
                        shift=shifts[sid,d]
                        remaining,longest=free[sid,d]
                        max_remaining=remaining if max_remaining is None else max(max_remaining,remaining)
                        if qualified and eligible(t,shift,d) and remaining>=t['quarters']:
                            if longest is None:
                                unknown_days.append(d)
                            elif longest>=t['quarters']:
                                compatible.append(d)
                    options.append({'staff_id':sid,'staff_name':w['name'],'skill_qualified':qualified,
                                    'max_remaining_quarters':max_remaining,'compatible_days':compatible,
                                    'unknown_time_days':unknown_days})
                candidates.append({'task_id':t['task_id'],'animal_id':t['animal_id'],'animal_name':t['animal_name'],
                                   'label':t['label'],'skill':t['skill'],'quarters':t['quarters'],'priority':t['priority'],
                                   'earliest':t['earliest'],'due':t['due'],'workers':options})
        return {'analysis_start':days[0],'analysis_end':days[-1],'analysis_days':days,
                'candidate_days':opportunity_days,'scope':'existing_weekly_tasks; historical assignments excluded; candidates on time only',
                'daily':daily,'affected_tasks':affected,'candidates':candidates,
                'affected_task_count':len(affected),
                'over_capacity_day_count':sum(bool(r['over_capacity_quarters']) for r in daily),
                'checked_assignment_count':sum(len(v) for k,v in by_shift.items() if staff_id is None or k[0]==staff_id),
                'candidate_checks':candidate_checks,'solver_calls':0,'elapsed_ms':round((time.monotonic()-started)*1000,2)}

    @router.get('/resource-impact')
    def current_resource_impact(request: Request,staff_id: int|None=None,day: date|None=None):
        if request.state.user_id!=1:
            raise HTTPException(403,'僅管理者可查看資源影響')
        if day is not None and day<today():
            raise HTTPException(409,'歷史班表只供查閱')
        with legacy.connect() as db:
            db.execute('PRAGMA query_only=ON')
            db.execute('BEGIN')
            if staff_id is not None and not db.execute('SELECT 1 FROM staff WHERE id=? AND profile_id=1',(staff_id,)).fetchone():
                raise HTTPException(404,'找不到員工')
            days=[day.isoformat()] if day is not None else impact_days(db,staff_id)
            return resource_impact(db,days,staff_id=staff_id)

    def staff_impact_version(db,staff_id,item):
        # Same existing revision and deterministic CAS contract as shift preview.
        return hashlib.sha256(json.dumps([revision(db),staff_id,item.model_dump(mode='json')],
                              sort_keys=True,separators=(',',':')).encode()).hexdigest()

    def staff_impact_preview(db,staff_id,item):
        legacy.validate_shift(item)
        if item.profile_id!=1 or not set(item.skills)<=legacy.VALID_SKILLS:
            raise HTTPException(422,'僅支援目前收容所及合法技能')
        old=db.execute('SELECT * FROM staff WHERE id=? AND profile_id=1',(staff_id,)).fetchone() if staff_id is not None else None
        if staff_id is not None and old is None:
            raise HTTPException(404,'找不到員工')
        days=impact_days(db,staff_id) if staff_id is not None else week_days(today(),rolling=True)
        target=staff_id if staff_id is not None else 0
        proposed={'id':target,**item.model_dump()}
        before=resource_impact(db,days,staff_id=target,include_candidates=False)
        after=resource_impact(db,days,staff_id=target,proposed_staff=proposed)
        previous_skills=set(legacy.staff_row(old)['skills']) if old is not None else set()
        return {'operation':'change_staff' if old is not None else 'add_staff',
                'preview_version':staff_impact_version(db,staff_id,item),
                'before_daily':before['daily'],'impact':after,
                'skills_added':sorted(set(item.skills)-previous_skills),'skills_removed':sorted(previous_skills-set(item.skills)),
                'write_blocker':legacy.staff_edit_blocker(db,staff_id,item) if old is not None else None,
                'confirmation_required':True}

    @router.post('/staff/impact-preview')
    def new_staff_impact_preview(item: legacy.StaffInput,request: Request):
        if request.state.user_id!=1:
            raise HTTPException(403,'此操作僅管理者可執行')
        with legacy.connect() as db:
            db.execute('PRAGMA query_only=ON')
            db.execute('BEGIN')
            return staff_impact_preview(db,None,item)

    @router.post('/staff/{staff_id}/impact-preview')
    def edit_staff_impact_preview(staff_id: int,item: legacy.StaffInput,request: Request):
        if request.state.user_id!=1:
            raise HTTPException(403,'此操作僅管理者可執行')
        with legacy.connect() as db:
            db.execute('PRAGMA query_only=ON')
            db.execute('BEGIN')
            return staff_impact_preview(db,staff_id,item)

    class ShiftInput(BaseModel):
        attending: bool
        shift_start: str
        shift_end: str
        break_start: str | None = None
        break_end: str | None = None
        scheduled_hours: float = Field(ge=0, le=24)
        available_hours: float = Field(ge=0, le=24)
        expected_preview: str | None = Field(default=None, pattern=r'^[a-f0-9]{64}$')


    def validate_shift_input(day, body):
        if day < today():
            raise HTTPException(409, '歷史班表只供查閱')
        start, end = slot(body.shift_start), slot(body.shift_end)
        if start >= end or bool(body.break_start) != bool(body.break_end) or (
            body.break_start and not start <= slot(body.break_start) < slot(body.break_end) <= end
        ):
            raise HTTPException(422, '班表或休息時間無效')

    def shift_version(db,staff_id,day,body):
        return hashlib.sha256(json.dumps([revision(db),staff_id,day.isoformat(),
            body.model_dump(mode='json',exclude={'expected_preview'})],sort_keys=True,separators=(',',':')).encode()).hexdigest()

    @router.post('/shifts/{staff_id}/{day}/impact-preview')
    def shift_preview(staff_id: int,day: date,body: ShiftInput,request: Request):
        if request.state.user_id!=1:
            raise HTTPException(403,'此操作僅管理者可執行')
        validate_shift_input(day,body)
        with legacy.connect() as db:
            db.execute('PRAGMA query_only=ON')
            db.execute('BEGIN')
            days=[day.isoformat()]
            _,shifts=shifts_for(db,days)
            old=shifts.get((staff_id,days[0]))
            if not old:
                raise HTTPException(404,'找不到員工')
            new={**old,**body.model_dump(exclude={'expected_preview'})}
            staff_leave.normalize(staff_leave.LeaveInput(**old['leave']),new,slot)
            tasks=[t for t in tasks_for(db,days) if t['staff_id']==staff_id and t['day']==days[0] and t['state']!='cancelled']
            affected=[]
            used=sum(t['quarters'] for t in tasks)
            for task in tasks:
                reasons=[]
                start=task['start']
                if not new['attending']: reasons.append('SCHEDULE.ATTENDANCE')
                if not eligible(task,new,days[0]) or start is None or not any(lo<=start and start+task['quarters']<=hi for lo,hi in windows(new)):
                    reasons.append('SCHEDULE.ELIGIBILITY')
                if used>daily_limit(new): reasons.append('SCHEDULE.DAILY_CAPACITY')
                if reasons:
                    affected.append({'task_id':task['task_id'],'state':task['state'],'fixed':fixed_task(task),'rule_ids':reasons})
            before=resource_impact(db,days,staff_id=staff_id,include_candidates=False)
            impact=resource_impact(db,days,staff_id=staff_id,proposed_shift=body.model_dump(exclude={'expected_preview'}))
            return {'operation':'change_shift','staff_id':staff_id,'day':days[0],
                    'before_daily':before['daily'],'impact':impact,'skills_added':[],'skills_removed':[],'write_blocker':None,
                    'preview_version':shift_version(db,staff_id,day,body),
                    'before_capacity_quarters':daily_limit(old),'after_capacity_quarters':daily_limit(new),
                    'assigned_quarters':used,'affected_tasks':affected,'confirmation_required':True,
                    'preserved':['assignments','completed_reports','clinical_records'],
                    'requires_rescheduling_review':bool(affected)}

    @router.put('/shifts/{staff_id}/{day}')
    def save_shift(staff_id: int, day: date, body: ShiftInput):
        validate_shift_input(day,body)
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            migrate(db)
            if not db.execute('SELECT 1 FROM staff WHERE id=? AND profile_id=1', (staff_id,)).fetchone():
                raise HTTPException(404, '找不到員工')
            if body.expected_preview and body.expected_preview!=shift_version(db,staff_id,day,body):
                raise HTTPException(409,'班表影響預覽已失效')
            _,shifts=shifts_for(db,[day.isoformat()])
            old=shifts[staff_id,day.isoformat()]
            proposed=body.model_dump(exclude={'expected_preview'})
            staff_leave.normalize(staff_leave.LeaveInput(**old['leave']),{**old,**proposed},slot)
            if db.execute('SELECT 1 FROM staff_daily_shifts WHERE staff_id=? AND day=?',(staff_id,day.isoformat())).fetchone() and all(old[k]==v for k,v in proposed.items()):
                return {'ok':True,'changed':False}
            db.execute("""INSERT INTO staff_daily_shifts VALUES (?,?,?,?,?,?,?,?,?)
                ON CONFLICT(staff_id,day) DO UPDATE SET attending=excluded.attending,
                shift_start=excluded.shift_start,shift_end=excluded.shift_end,break_start=excluded.break_start,
                break_end=excluded.break_end,scheduled_hours=excluded.scheduled_hours,available_hours=excluded.available_hours""",
                (staff_id, day.isoformat(), body.attending, body.shift_start, body.shift_end,
                 body.break_start, body.break_end, body.scheduled_hours, body.available_hours))
            db.execute("INSERT INTO weekly_events(staff_id,event,shift_day) VALUES (?,?,?)",
                       (staff_id,"shift" if body.attending else "leave",day.isoformat()))
        return {'ok': True}


    def leave_proposal(db, staff_id, day, body):
        if day < today():
            raise HTTPException(409, '歷史班表只供查閱')
        d=day.isoformat()
        _,shifts=shifts_for(db,[d])
        shift=shifts.get((staff_id,d))
        if shift is None:
            raise HTTPException(404,'找不到員工')
        value=staff_leave.normalize(body,shift,slot)
        current_revision=revision(db)
        version=hashlib.sha256(json.dumps([current_revision,'leave',staff_id,d,value],sort_keys=True).encode()).hexdigest()
        return shift,value,version,current_revision

    @router.post('/leave/{staff_id}/{day}/impact-preview')
    def leave_preview(staff_id:int,day:date,body:staff_leave.LeaveInput,request:Request):
        if request.state.user_id!=1:
            raise HTTPException(403,'此操作僅管理者可執行')
        with legacy.connect() as db:
            db.execute('PRAGMA query_only=ON')
            db.execute('BEGIN')
            shift,value,version,current_revision=leave_proposal(db,staff_id,day,body)
            days=[day.isoformat()]
            before=resource_impact(db,days,staff_id=staff_id,include_candidates=False)
            proposed={**shift,'leave':value}
            after=resource_impact(db,days,staff_id=staff_id,proposed_shift={'leave':value})
            affected=leave_affected(db,staff_id,days[0],shift,proposed)
            disposition_tasks=[{
                'task_id':task['task_id'],'animal_name':task['animal_name'],'label':task['label'],
                'start_time':clock(task['start']),
                'end_time':clock(task['start']+task['quarters']) if task['start'] is not None else None,
            } for task in affected]
            return {'operation':'change_leave','staff_id':staff_id,'day':days[0],
                    'before_daily':before['daily'],'impact':after,'disposition_tasks':disposition_tasks,'skills_added':[],'skills_removed':[],
                    'write_blocker':None,'preview_version':version,'confirmation_required':True,
                    'before_capacity_quarters':daily_limit(shift),
                    'after_capacity_quarters':daily_limit({**shift,'leave':value})}

    def leave_affected(db, staff_id, day, original, proposed):
        assigned=[task for task in tasks_for(db,[day])
                  if task['staff_id']==staff_id and task['day']==day and task['state']!='cancelled']
        eligible_states=('pending','in_progress')
        affected=[task for task in assigned
                  if task['state'] in eligible_states and task['start'] is not None
                  and staff_leave.overlaps(proposed,task['start'],task['start']+task['quarters'],slot)]
        affected_ids={task['task_id'] for task in affected}
        remaining=[task for task in assigned if task['task_id'] not in affected_ids]
        before_limit,after_limit=daily_limit(original),daily_limit(proposed)
        if after_limit < before_limit:
            # Resolve the additional shortage caused by the leave. Retain the
            # most urgent remaining work and preserve all immutable placements.
            prior_shortage=max(0,sum(t['quarters'] for t in assigned)-before_limit)
            shortage=sum(t['quarters'] for t in remaining)-after_limit-prior_shortage
            for task in sorted(remaining,key=lambda t:(t['priority'],t['due'] or '9999-12-31',t['task_id']),reverse=True):
                if shortage<=0:
                    break
                if task['state']=='pending' and task['is_active'] and not fixed_task(task):
                    affected.append(task)
                    shortage-=task['quarters']
        return affected

    def dispose_leave_tasks(db, affected, day, disposition, uid, now):
        for task in affected:
            if fixed_task(task) or not task['is_active']:
                raise HTTPException(409,f"無法移動固定或已開始的任務：{task['animal_name']} · {task['label']}")
        for task in affected:
            audit_task(db,task,uid,'unassign')
            db.execute("""UPDATE weekly_tasks SET staff_id=NULL,day=NULL,start=NULL,
                       reason='請假後放回待指派任務池' WHERE task_id=?""",(task['task_id'],))
        if disposition=='pool':
            return
        last_day = day+timedelta(days=27)
        days = [(day+timedelta(days=i)).isoformat() for i in range((last_day-day).days+1)]
        workers,shifts=shifts_for(db,days)
        occupied=defaultdict(list)
        for task in tasks_for(db,days):
            if task['state']!='cancelled' and task['staff_id'] is not None:
                occupied[task['staff_id'],task['day']].append(task)
        frozen=[{**task,'locked':1} for assigned in occupied.values() for task in assigned]
        previous_period={}
        plan={}
        floor=(now.hour*60+now.minute+int(bool(now.second or now.microsecond))+14)//15
        ordered=sorted(affected,key=lambda t:(t['due'] or '9999-12-31',t['priority'],t['task_id']))
        for task in ordered:
            length=task['quarters']
            candidates=[]
            if length>0:
                for d in days:
                    if not earliest_allows(task,d) or (task['due'] and d>task['due']):
                        continue
                    for sid in sorted(workers):
                        shift=shifts[sid,d]
                        assigned=occupied[sid,d]
                        if not eligible(task,shift,d) or length+sum(a['quarters'] for a in assigned)>daily_limit(shift):
                            continue
                        if any(a['start'] is None or a['quarters']<=0 for a in assigned):
                            continue
                        for lo,hi in windows(shift):
                            for start in range(max(lo,floor if d==now.date().isoformat() else 0),hi-length+1):
                                if assignment_conflicts(task['task_id'],sid,d,start,length,assigned):
                                    continue
                                period=(d,start>=48)
                                reused=sid in previous_period and period<=previous_period[sid]
                                candidates.append((reused,d,start,sid))
            if not candidates:
                plan, status = solve(
                    frozen+[{**item,'staff_id':None,'day':None,'start':None} for item in ordered],
                    workers,shifts,days,leave_start_floor=(now.date().isoformat(),floor))
                if len(plan)!=len(ordered):
                    cause='找不到整批合法時段' if status=='INFEASIBLE' else '無法確認整批可行時段'
                    raise HTTPException(409,f"28 日內{cause}：{task['animal_name']} · {task['label']}")
                break
            _,d,start,sid=min(candidates)
            plan[task['task_id']]=(sid,d,start)
            occupied[sid,d].append({**task,'staff_id':sid,'day':d,'start':start})
            previous_period[sid]=max(previous_period.get(sid,(d,start>=48)),(d,start>=48))

        for task in ordered:
            sid,d,start=plan[task['task_id']]
            _,_,blockers=placement_diagnostics(db,task,MoveInput(staff_id=sid,day=date.fromisoformat(d),start_time=clock(start)))
            if blockers:
                raise HTTPException(409,blockers[0]['reason'])
            audit_task(db, task, uid, 'assign')
            db.execute('UPDATE weekly_tasks SET staff_id=?,day=?,start=?,reason=NULL WHERE task_id=?',
                       (sid,d,start,task['task_id']))

    @router.put('/leave/{staff_id}/{day}')
    def save_leave(staff_id:int,day:date,body:staff_leave.LeaveInput,request:Request):
        if request.state.user_id!=1:
            raise HTTPException(403,'此操作僅管理者可執行')
        with legacy.lock,legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            shift,value,version,current_revision=leave_proposal(db,staff_id,day,body)
            proposed={**shift,'leave':value}
            affected=leave_affected(db,staff_id,day.isoformat(),shift,proposed)
            if shift['leave']==value and (not body.disposition or not affected):
                return {'ok':True,'changed':False}
            # Direct saves use the revision of the form's read snapshot; the
            # legacy preview token remains supported for existing callers.
            if body.expected_revision is not None:
                if body.expected_revision != current_revision or (body.expected_preview is not None and body.expected_preview != version):
                    raise HTTPException(409,'請假或排程資料已變更，請重新載入設定')
            elif body.expected_preview!=version:
                raise HTTPException(409,'請假影響預覽已變更，請重新預覽')
            changed=staff_leave.write(db,staff_id,day.isoformat(),request.state.user_id,value)
            if affected and body.disposition:
                dispose_leave_tasks(db,affected,day,body.disposition,request.state.user_id,datetime.now(TAIPEI))
            return {'ok':True,'changed':changed}

    def local_solve(tasks, workers, shifts, days, policy, events, lunch_ids, time_limit=None, *, applied_backlog=None):
        """Bounded local repair. Only an explicit global request may run global."""
        started=time.monotonic()
        # Shared wall-clock budget includes enumeration, model construction
        # and validation. In-process CP-SAT/build calls cannot be forcibly
        # interrupted; an over-budget candidate is never published.
        budget=time_limit if time_limit is not None else 12.0
        attempts=[]
        movable=[t for t in tasks if t['state']=='pending' and t['is_active'] and not t['locked'] and not fixed_task(t)]
        by_id={t['task_id']:t for t in movable}
        animal_ids, exact_task_ids = task_event_scope(events, tasks)
        known_backlog = applied_backlog if isinstance(applied_backlog, dict) else {}
        old_backlog = {tid for tid, fingerprint in backlog_snapshot(movable, placement).items()
                       if known_backlog.get(tid) == fingerprint}
        staff_ids, _ = staff_event_scope(events)
        invalid=current_conflicts(tasks,shifts,placement,fixed_task,eligible,windows,
                                  daily_limit,earliest_allows,today().isoformat())
        affected={t['task_id'] for t in movable if t['task_id'] in invalid
                  or (any(v is None for v in placement(t)) and t['task_id'] not in old_backlog)
                  or t['animal_id'] in animal_ids or t['task_id'] in exact_task_ids
                  or t['staff_id'] in staff_ids or t['task_id'] in lunch_ids}
        frozen_pending=old_backlog-affected
        initial=len(affected)
        by_shift=defaultdict(list)
        for task in tasks:
            sid,day,start=placement(task)
            if task['state'] != 'cancelled' and sid is not None and day is not None and start is not None:
                by_shift[sid,day].append(task)
        boundary_count=None
        skip=None
        unresolved=[by_id[t] for t in sorted(affected)]

        def result(changes,status,reason=None,solver_status=None):
            return changes,status,{'scope':'local','affected_count':len(affected),
                'movable_count':len(movable),'initial_affected_count':initial,
                'exact_event_task_ids':sorted(exact_task_ids),
                'preserved_backlog_task_ids':sorted(frozen_pending),
                'expanded_count':len(affected)-initial,'candidate_boundary_count':boundary_count,
                'expansion_skip_reason':skip,'fallback_reason':reason,
                'local_solver_status':solver_status,'no_change':status=='NO_CHANGE',
                'requires_explicit_global':status=='UNKNOWN',
                'unresolved_task_ids':sorted({t['task_id'] for t in unresolved}|(invalid-set(by_id))) if status=='UNKNOWN' else [],
                'elapsed_ms':round((time.monotonic()-started)*1000,2),
                'solver_attempts':attempts,'requested_solver_budget_seconds':time_limit}

        if events is None:
            return result([],'UNKNOWN','missing_applied_baseline')
        if any(e['animal_id'] is None and e['staff_id'] is None for e in events):
            return result([],'UNKNOWN','unknown_event_scope')
        if any(t['state']!='cancelled' and (type(t['quarters']) is not int or t['quarters']<=0) for t in tasks):
            unresolved=[t for t in tasks if t['state']!='cancelled' and (type(t['quarters']) is not int or t['quarters']<=0)]
            return result([],'UNKNOWN','invalid_task_duration')
        if invalid-set(by_id):
            return result([],'UNKNOWN','fixed_or_nonmovable_conflict')
        if not affected:
            return result([],'NO_CHANGE')
        # A directly identified single task is a bounded L1 repair even
        # when it happens to be the only movable task. Never expand to all.
        if len(movable)>1 and len(affected)>=len(movable):
            return result([],'UNKNOWN','all_movable_tasks_affected')
        reason='primary_quality_not_certified'
        # Three nested neighborhoods: direct repair, one blocking assignment,
        # then a larger bounded batch. Never release all movable tasks.
        for level in range(3):
            remaining=budget-(time.monotonic()-started)
            if remaining<0.01:
                reason='local_budget_exhausted'
                break
            added=[]
            if level:
                # A displaced blocker may itself need another resource. L3
                # explores relocation leads from the current neighborhood,
                # even when only the original task remained unassigned.
                roots=unresolved if level==1 else [by_id[t] for t in sorted(affected)]
                try:
                    boundary=expansion_candidates(roots,affected,by_shift,shifts,today().isoformat(),
                                                  earliest_allows,eligible,windows,daily_limit,placement,
                                                  movable_ids=set(by_id),deadline=started+budget)
                except TimeoutError:
                    reason='local_budget_exhausted'
                    break
                remaining=budget-(time.monotonic()-started)
                if remaining<0.01:
                    reason='local_budget_exhausted'
                    break
                boundary_count=len(boundary)
                # Leave at least one movable task frozen. Explicit global is
                # required when no smaller neighborhood remains.
                room=len(movable)-len(affected)-1
                count=min(len(boundary),room,1 if level==1 else 8)
                if count<=0:
                    skip='no_candidate_boundary' if not boundary else 'would_cover_all_movable'
                    break
                added=boundary[:count]
                affected.update(added)
            frozen=[dict(t,locked=1) if t['task_id'] in by_id and t['task_id'] not in affected
                    and t['task_id'] not in frozen_pending else t for t in tasks]
            detail={'scope':'local' if not level else 'local_expanded',
                    'level':level+1,'affected_count':len(affected),'affected_task_ids':sorted(affected),
                    'candidate_boundary_count':boundary_count if level else None,'added_task_ids':added}
            attempts.append(detail)
            try:
                changes,status=solve(frozen,workers,shifts,days,policy,
                                     time_limit=remaining/(3-level),diagnostics=detail,local_stability=True,
                                     frozen_pending=frozen_pending)
            except HTTPException as exc:
                if exc.status_code!=409:
                    raise
                # 409 may be pre-solver fixed-boundary validation, not a
                # CP-SAT proof of infeasibility. Do not report a proof.
                detail['status']='BOUNDARY_REJECTED'
                reason='local_boundary_rejected'
                unresolved=[by_id[t] for t in sorted(affected)]
                continue
            if time.monotonic()-started>=budget:
                reason='local_budget_exhausted'
                unresolved=[by_id[t] for t in sorted(affected)]
                break
            if status not in ('OPTIMAL','FEASIBLE'):
                reason='local_no_incumbent'
                unresolved=[by_id[t] for t in sorted(affected)]
                continue
            after=validate_candidate_changes(tasks,changes,placement,fixed_task,days,affected)
            if after is None:
                reason='local_result_validation_failed'
                unresolved=[by_id[t] for t in sorted(affected)]
                break
            unresolved=local_unresolved_tasks(movable,affected,after,placement,frozen_pending)
            # Validate all placements independently of CP-SAT, including fixed
            # resources and capacity. Never publish a partial candidate.
            conflicts=candidate_conflicts(tasks,after,shifts,placement,fixed_task,eligible,windows,
                                          daily_limit,earliest_allows,today().isoformat())
            if conflicts:
                reason='local_result_validation_failed'
                unresolved=[by_id[t] for t in sorted(affected)]
                break
            if time.monotonic()-started>=budget:
                reason='local_budget_exhausted'
                unresolved=[by_id[t] for t in sorted(affected)]
                break
            if not unresolved:
                return result(changes,'FEASIBLE',solver_status=status)
            reason='primary_quality_not_certified'
        return result([],'UNKNOWN',reason)


    def initial_revision():
        with legacy.lock,legacy.connect() as db:
            db.execute('BEGIN')
            return revision(db)

    @router.post('/initial-preview')
    def initial_preview(request:Request):
        if request.state.user_id!=1:raise HTTPException(403,'僅管理者可自動排程')
        day=today()
        owner=hashlib.sha256(request.headers.get('Authorization','').encode()).hexdigest()
        try:
            result=initial_dispatch.for_database(legacy.DB,durable=os.getenv('SHELTER_INITIAL_DISPATCH_DURABLE')=='1').preview(owner,day.isoformat(),initial_revision,
                       lambda:build_preview(day,True,'coverage_first','global',automatic_login=True))
            return {**result,'changed':False}
        except DispatchConflict as exc:raise HTTPException(409,'初始排程已嘗試或資料已更新，請手動重新排程') from exc
        except DispatchCapacity as exc:raise HTTPException(503,'初始排程暫存已滿，請手動重新排程') from exc

    @router.post('/initial-apply/{plan_id}')
    def initial_apply(plan_id:str,request:Request):
        if request.state.user_id!=1:raise HTTPException(403,'僅管理者可自動排程')
        owner=hashlib.sha256(request.headers.get('Authorization','').encode()).hexdigest()
        def commit(pid):
            request.state.resource_initial_dispatch=True
            receipt=apply(pid,request)
            request.state.resource_initial_receipt=receipt.get('decision_trace')
            return request.state.resource_initial_revision
        try:
            result=initial_dispatch.for_database(legacy.DB,durable=os.getenv('SHELTER_INITIAL_DISPATCH_DURABLE')=='1').apply(owner,plan_id,initial_revision,commit)
            receipt=getattr(request.state,'resource_initial_receipt',None)
            return {**result,**({'decision_trace':receipt} if receipt else {})}
        except DispatchConflict as exc:raise HTTPException(409,'初始排程資料已變更，請手動重新排程') from exc
        except DispatchCapacity as exc:raise HTTPException(503,'初始排程暫存無法使用，請手動重新排程') from exc

    @router.post('/preview')
    def preview(week: date, rolling: bool = False,
                priority_policy: Literal['coverage_first','urgent_first'] = 'coverage_first',
                strategy: Literal['global','local'] = 'global', solver_budget_seconds: float | None = None):
        return build_preview(week,rolling,priority_policy,strategy,solver_budget_seconds)

    def build_preview(week,rolling=False,priority_policy='coverage_first',strategy='global',
                      solver_budget_seconds=None,*,chat_origin=None,required_events=(),required_shift_day=None,automatic_login=False):
        if strategy == 'local' and not local_schedule_enabled():
            raise HTTPException(409,'局部重新排程暫停使用，請重新預覽全域排程')
        # Internal, explicit event assertions are not arbitrary filters or new writers.
        if required_events and (chat_origin is None or len(required_events)>3
                or len(required_events)!=len(set(required_events))
                or any(e not in ('leave','shift','urgent_task') for e in required_events)):
            raise HTTPException(422,'不支援的排程事件條件')
        if solver_budget_seconds is not None and (not math.isfinite(solver_budget_seconds) or not 0.1<=solver_budget_seconds<=120):
            raise HTTPException(422,'求解預算須介於 0.1 至 120 秒')
        days = week_days(week, rolling)
        if required_shift_day is not None and (chat_origin is None or not rolling or not required_events
                or any(e not in ('leave','shift') for e in required_events)
                or type(required_shift_day) is not date or required_shift_day.isoformat() not in days):
            raise HTTPException(422,'不支援的班表日期事件條件')
        if days[-1] < today().isoformat():
            raise HTTPException(409, '歷史週只供查閱')
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            migrate(db)
            if chat_origin is not None:
                # Reserve the authenticated session before releasing the lock
                # for solving. A different login must not claim an empty
                # session through the clear endpoint while a plan is in flight.
                validate_chat_session_version(db,chat_origin)
                db.execute("""INSERT INTO ai_chat_sessions(user_id,session_id,auth_context)
                    VALUES (1,?,?) ON CONFLICT(user_id,session_id) DO UPDATE
                    SET auth_context=excluded.auth_context
                    WHERE ai_chat_sessions.auth_context IS NULL OR ai_chat_sessions.auth_context=''""",
                    (chat_origin['session_id'],chat_origin['auth_context']))
            version = revision(db)
            events=None
            required_event_counts=None
            required_event_baseline=None
            local_event_baseline=None
            local_baseline_digest=None
            applied_backlog=None
            exact_shift_counts=None
            if strategy=='local' or required_events:
                applied=db.execute('SELECT * FROM weekly_applied WHERE week=?',(days[0],)).fetchone()
                if applied:
                    if strategy=='local':
                        local_event_baseline=applied['event_id']
                        local_baseline_digest=applied_baseline_digest(applied)
                        try:
                            recorded=json.loads(applied['body'])
                            if isinstance(recorded,dict) and recorded.get('days')==days:
                                applied_backlog=recorded.get('backlog_snapshot')
                        except (TypeError,ValueError):
                            pass  # Legacy/malformed baseline cannot prove old backlog.
                    events=rows(db,'SELECT animal_id,staff_id,event,shift_day,task_id FROM weekly_events WHERE id>? ORDER BY id',(applied['event_id'],))
            if required_events:
                if events is None:
                    raise HTTPException(409,'此起始日尚無已套用排程，無法核對上次套用後的事件；請先使用一般排程預覽。')
                required_event_baseline=applied['event_id']
                required_event_counts={kind:sum(e['event']==kind and
                    e['animal_id' if kind=='urgent_task' else 'staff_id'] is not None for e in events)
                    for kind in required_events}
                if not all(required_event_counts.values()):
                    raise HTTPException(409,'上次套用後未找到所有指定的已登錄事件；請核對實際班表及任務紀錄。')
                if required_shift_day is not None:
                    exact_shift_counts={kind:sum(e['event']==kind and e['staff_id'] is not None
                        and e['shift_day']==required_shift_day.isoformat() for e in events)
                        for kind in required_events}
                    if not all(exact_shift_counts.values()):
                        raise HTTPException(409,'上次套用後未找到指定班表日期的所有事件；日期未知的紀錄不計入。')
            # Only apply may persist carry-forward and population changes.
            db.execute('SAVEPOINT preview_population')
            try:
                if chat_origin is not None:
                    # The normal resource view may persist exactly this population.
                    # Accept only the captured full revision, never a weaker subset.
                    populate(db,days)
                    read_revision=revision(db)
                # Local repair must not implicitly requeue historical care work.
                # Explicit global optimization retains the original behavior.
                populate(db, days, reschedule_overdue=strategy=='global')
                if chat_origin is not None:
                    solve_revision=revision(db)
                workers, shifts = shifts_for(db, days)
                tasks = tasks_for(db, days)
            finally:
                db.execute('ROLLBACK TO preview_population')
                db.execute('RELEASE preview_population')
        # Preview must not change any existing placement. Only unlock invalid lunch
        # placements in the solver's private copy; apply handles the actual update.
        lunch_start, lunch_end = legacy.SHELTER_LUNCH
        lunch_ids = {t['task_id'] for t in tasks if t['state'] == 'pending' and t['is_active']
                     and t['day'] and t['day'] >= today().isoformat() and t['start'] is not None
                     and t['start'] < lunch_end and t['start'] + t['quarters'] > lunch_start}
        solver_tasks = [dict(t, locked=0) if t['task_id'] in lunch_ids else t for t in tasks]
        if strategy=='local':
            changes,status,diagnostics=local_solve(solver_tasks,workers,shifts,days,priority_policy,events,lunch_ids,solver_budget_seconds,
                                                  applied_backlog=applied_backlog)
        else:
            started=time.monotonic()
            detail={'scope':'global'}
            changes,status=solve(solver_tasks,workers,shifts,days,priority_policy,time_limit=solver_budget_seconds,diagnostics=detail)
            if status in ('OPTIMAL','FEASIBLE'):
                after=validate_candidate_changes(solver_tasks,changes,placement,fixed_task,days)
                if after is None or candidate_conflicts(solver_tasks,after,shifts,placement,fixed_task,
                        eligible,windows,daily_limit,earliest_allows,today().isoformat()):
                    raise HTTPException(409,'排程候選方案未通過獨立驗證')
            diagnostics={'scope':'global','fallback_reason':None,'elapsed_ms':round((time.monotonic()-started)*1000,2),
                         'solver_attempts':[detail],'requested_solver_budget_seconds':solver_budget_seconds}
        if required_event_counts is not None:
            diagnostics['required_event_counts']=required_event_counts
            diagnostics['event_evidence_scope']='after_selected_applied_event_id_not_shift_date'
            # Date provenance is diagnostic only. Keep the original event presence
            # assertion and conservative local/global solver scope unchanged.
            shift_dates={}
            for kind in ('leave','shift'):
                if kind not in required_event_counts:
                    continue
                counts={'in_window':0,'outside_window':0,'unknown':0}
                for event in events:
                    if event['event']!=kind or event['staff_id'] is None:
                        continue
                    try:
                        day=date.fromisoformat(event['shift_day'])
                        canonical=day.isoformat()
                        if canonical!=event['shift_day']:
                            raise ValueError('noncanonical shift day')
                    except (TypeError,ValueError):
                        counts['unknown']+=1
                    else:
                        counts['in_window' if canonical in days else 'outside_window']+=1
                shift_dates[kind]=counts
            diagnostics['required_shift_date_counts']=shift_dates
            if exact_shift_counts is not None:
                diagnostics['event_evidence_scope']='after_selected_applied_event_id_and_exact_shift_date'
                diagnostics['required_shift_day']=required_shift_day.isoformat()
                diagnostics['required_exact_shift_event_counts']=exact_shift_counts
        diagnostics['quality']=schedule_quality(solver_tasks,changes,days,workers,shifts,priority_policy)
        for change in changes:
            if change['task_id'] in lunch_ids:
                change['unlock_lunch'] = True
        plan_id = uuid4().hex
        proposal={'changes':changes,'status':status,'days':days,'priority_policy':priority_policy,
                  'strategy':strategy,'rescheduling':diagnostics}
        if automatic_login:proposal['automatic_login']=True
        if required_event_baseline is not None:
            proposal['required_event_baseline']=required_event_baseline
        if local_event_baseline is not None:
            proposal['local_event_baseline']=local_event_baseline
            proposal['local_baseline_digest']=local_baseline_digest
        if chat_origin is not None:
            proposal['chat_origin']={**chat_origin,'expires_at':(datetime.now(TAIPEI)+timedelta(minutes=15)).isoformat(),
                                     'read_revision':read_revision,'solve_revision':solve_revision}
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            if chat_origin is not None:
                validate_chat_session_version(db,chat_origin)
            if required_event_baseline is not None:
                check_event_baseline(db,days[0],required_event_baseline)
            if local_event_baseline is not None:
                check_event_baseline(db,days[0],local_event_baseline,local_baseline_digest)
            if automatic_login and revision(db)!=version:
                raise HTTPException(409,'初始排程資料已變更，請手動重新排程')
            if strategy=='local' and revision(db) not in ({version,read_revision} if chat_origin is not None else {version}):
                raise HTTPException(409,'班表事件或排程資料已變更，請重新預覽')
            if exact_shift_counts is not None and revision(db) not in (version,read_revision):
                raise HTTPException(409,'班表事件或排程資料已變更，請重新預覽')
            if status in ('OPTIMAL','FEASIBLE'):
                db.execute('INSERT INTO weekly_plans VALUES (?,?,?,?)',
                           (plan_id,days[0],version,json.dumps(proposal)))
        result={'plan_id':plan_id if status in ('OPTIMAL','FEASIBLE') else None,
                'changes':changes,'solver_status':status,'priority_policy':priority_policy,
                'strategy':strategy,'days':days,'rescheduling':diagnostics}
        if chat_origin is not None:
            result['origin']='chat'
        return result

    def applied_baseline_digest(row):
        return hashlib.sha256(json.dumps(dict(row),sort_keys=True).encode()).hexdigest()

    def check_event_baseline(db,week,expected,expected_digest=None):
        current=db.execute('SELECT * FROM weekly_applied WHERE week=?',(week,)).fetchone()
        if (not current or current['event_id']!=expected or
                (expected_digest is not None and applied_baseline_digest(current)!=expected_digest)):
            raise HTTPException(409,'排程事件基準已更新，請重新預覽')

    def authorized_chat_origin(origin,request):
        return (isinstance(origin,dict) and request.state.user_id==1 and
                origin.get('auth_context')==reversal.authorization_context(request.headers.get('Authorization','')))

    def validate_chat_origin(db,origin,request):
        if not authorized_chat_origin(origin,request):
            raise HTTPException(403,'排程預覽不屬於目前登入')
        if datetime.fromisoformat(origin['expires_at'])<=datetime.now(TAIPEI):
            raise HTTPException(409,'聊天排程預覽已過期，請重新預覽')
        validate_chat_session_version(db,origin)

    def validate_chat_session_version(db,origin):
        session=db.execute('SELECT session_version,auth_context,expires_at FROM ai_chat_sessions WHERE user_id=1 AND session_id=?',
                           (origin['session_id'],)).fetchone()
        version=session['session_version'] if session else 0
        if version!=origin['session_version'] or (session and session['auth_context'] and
                                                   session['auth_context']!=origin['auth_context']):
            raise HTTPException(409,'聊天對話已變動，請重新預覽')
        if session and session['expires_at'] and datetime.fromisoformat(session['expires_at'])<=datetime.now(TAIPEI):
            raise HTTPException(409,'聊天對話已過期，請重新預覽')

    @router.post('/cancel-preview/{plan_id}')
    @chat_telemetry.decision_endpoint('cancel_schedule_preview','plan_id')
    def cancel_chat_preview(plan_id:str,request:Request):
        if request.state.user_id!=1:
            raise HTTPException(403,'僅管理者可取消排程預覽')
        with legacy.lock,legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row=db.execute('SELECT body FROM weekly_plans WHERE plan_id=?',(plan_id,)).fetchone()
            if row:
                origin=json.loads(row['body']).get('chat_origin')
                if not authorized_chat_origin(origin,request):
                    raise HTTPException(403,'排程預覽不屬於目前登入')
                db.execute('DELETE FROM weekly_plans WHERE plan_id=?',(plan_id,))
        return {'ok':True,'status':'cancelled' if row else 'no_op'}

    def cancel_chat_session(sid,authorization):
        auth=reversal.authorization_context(authorization)
        with legacy.lock,legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            # A clear that races an in-flight solve must invalidate its later publication.
            # Keep unrelated login sessions and normal resource-page plans untouched.
            session=db.execute('SELECT auth_context FROM ai_chat_sessions WHERE user_id=1 AND session_id=?',(sid,)).fetchone()
            if session is None:
                db.execute('INSERT INTO ai_chat_sessions(user_id,session_id,session_version,auth_context) VALUES (1,?,1,?)',(sid,auth))
            elif not session['auth_context'] or session['auth_context']==auth:
                db.execute('UPDATE ai_chat_sessions SET session_version=session_version+1,auth_context=? WHERE user_id=1 AND session_id=?',(auth,sid))
            count=db.execute("""DELETE FROM weekly_plans
                WHERE json_extract(CASE WHEN json_valid(body) THEN body ELSE '{}' END,'$.chat_origin.session_id')=?
                AND json_extract(CASE WHEN json_valid(body) THEN body ELSE '{}' END,'$.chat_origin.auth_context')=?""",
                (sid,auth)).rowcount
        return {'ok':True,'cancelled_count':count}


    @router.post('/apply/{plan_id}')
    @chat_telemetry.decision_endpoint('apply_schedule_preview','plan_id',success_status='applied')
    def apply(plan_id: str,request:Request):
        if request.state.user_id!=1:
            raise HTTPException(403,'僅管理者可套用排程')
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            migrate(db)
            plan = db.execute('SELECT * FROM weekly_plans WHERE plan_id=?', (plan_id,)).fetchone()
            if not plan:
                raise HTTPException(409, '排程資料已變更，請重新預覽')
            proposal = json.loads(plan['body'])
            if (not isinstance(proposal, dict) or proposal.get('status') not in ('OPTIMAL', 'FEASIBLE')
                    or not isinstance(proposal.get('days'),list) or not proposal['days']
                    or not isinstance(proposal.get('changes'),list)
                    or proposal.get('strategy','global') not in ('local','global')
                    or any(not isinstance(c,dict) or 'reason' not in c
                           or (c['reason'] is not None and not isinstance(c['reason'],str))
                           or ('unlock_lunch' in c and type(c['unlock_lunch']) is not bool)
                           for c in proposal['changes'])):
                raise HTTPException(409, '此預覽沒有可套用的可行解')
            if proposal.get('strategy') == 'local' and not local_schedule_enabled():
                raise HTTPException(409,'局部重新排程暫停使用，請重新預覽全域排程')
            if proposal.get('automatic_login') is True and not getattr(request.state,'resource_initial_dispatch',False):
                raise HTTPException(409,'初始排程只能由原有登入排程入口套用')
            origin=proposal.get('chat_origin')
            allowed={plan['revision']}
            if origin is not None:
                validate_chat_origin(db,origin,request)
                allowed.add(origin['read_revision'])
            if revision(db) not in allowed:
                raise HTTPException(409,'排程資料已變更，請重新預覽')
            if 'required_event_baseline' in proposal:
                check_event_baseline(db,plan['week'],proposal['required_event_baseline'])
            if proposal.get('strategy')=='local':
                digest=proposal.get('local_baseline_digest')
                if ('local_event_baseline' not in proposal or not isinstance(digest,str)
                        or len(digest)!=64):
                    raise HTTPException(409,'局部排程預覽版本已變更，請重新預覽')
                check_event_baseline(db,plan['week'],proposal['local_event_baseline'],digest)
            if proposal.get('days'):
                if origin is not None:
                    populate(db,proposal['days'])
                populate(db, proposal['days'], reschedule_overdue=proposal.get('strategy','global')!='local')
            if origin is not None and revision(db)!=origin['solve_revision']:
                raise HTTPException(409,'預覽的任務集合已變更，請重新預覽')
            if proposal.get('days'):
                # A stored proposal cannot escape its selected seven-day window
                # or waive a genuine lock by inventing unlock_lunch metadata.
                try:
                    selected_days=week_days(date.fromisoformat(plan['week']),rolling=True)
                except (TypeError,ValueError):
                    raise HTTPException(409,'預覽排程窗口不正確')
                if proposal['days']!=selected_days:
                    raise HTTPException(409,'預覽排程窗口不正確')
                _,validation_shifts=shifts_for(db,selected_days)
                validation_tasks=tasks_for(db,selected_days)
                lunch_start,lunch_end=legacy.SHELTER_LUNCH
                lunch_ids={t['task_id'] for t in validation_tasks if t['state']=='pending' and t['is_active']
                           and t['day'] and t['day']>=today().isoformat() and t['start'] is not None
                           and t['start']<lunch_end and t['start']+t['quarters']>lunch_start}
                if any(c.get('unlock_lunch') and c.get('task_id') not in lunch_ids for c in proposal['changes']):
                    raise HTTPException(409,'預覽不可解除非午休衝突的鎖定')
                validation_tasks=[dict(t,locked=0) if t['task_id'] in lunch_ids else t for t in validation_tasks]
                after=validate_candidate_changes(validation_tasks,proposal['changes'],placement,fixed_task,selected_days)
                if after is None or candidate_conflicts(validation_tasks,after,validation_shifts,placement,
                        fixed_task,eligible,windows,daily_limit,earliest_allows,today().isoformat()):
                    raise HTTPException(409,'預覽候選方案未通過整體排程驗證')
            seen = set()
            for change in proposal['changes']:
                task = db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(change['task_id'],)).fetchone()
                if (not task or task['task_id'] in seen or task['state'] != 'pending'
                    or list(placement(task)) != change['before']
                    or (task['day'] and task['day'] < today().isoformat())
                    or (task['locked'] and not change.get('unlock_lunch'))):
                    raise HTTPException(409, '預覽任務已變更，請重新預覽')
                seen.add(task['task_id'])
                sid, day, start = change['after']
                if (sid is None) != (day is None) or (sid is None) != (start is None):
                    raise HTTPException(409,'預覽指派不完整，請重新預覽')
                if sid is not None and start is not None:
                    length = db.execute('SELECT quarters FROM weekly_tasks WHERE task_id=?',(change['task_id'],)).fetchone()[0]
                    lunch_start,lunch_end = legacy.SHELTER_LUNCH
                    if start<lunch_end and start+length>lunch_start:
                        raise HTTPException(409,'預覽包含與午休重疊的任務，請重新預覽')
                db.execute('UPDATE weekly_tasks SET staff_id=?,day=?,start=?,reason=?,locked=CASE WHEN ? THEN 0 ELSE locked END WHERE task_id=?',
                           (sid, day, start, change['reason'], bool(change.get('unlock_lunch')), change['task_id']))
            # Recheck final state after all simultaneous moves, inside the
            # transaction, so transient overlaps do not reject legal swaps.
            for change in proposal['changes']:
                sid,day,start=change['after']
                if sid is not None:
                    task=placement_task(db,change['task_id'])
                    _,_,blockers=placement_diagnostics(db,task,MoveInput(staff_id=sid,day=day,start_time=clock(start)))
                    if blockers:
                        raise HTTPException(409,blockers[0]['reason'])
            event, _ = event_state(db, plan['week'])
            # Record only the actual final task state, in the same apply transaction.
            applied_body={k:v for k,v in proposal.items() if k not in ('chat_origin','automatic_login')}
            if proposal.get('days'):
                applied_body['backlog_snapshot']=backlog_snapshot(tasks_for(db,proposal['days']),placement)
            db.execute('INSERT OR REPLACE INTO weekly_applied VALUES (?,?,?,?,?)',
                       (plan['week'], event, proposal['status'], json.dumps(applied_body),
                        datetime.now(TAIPEI).isoformat()))
            db.execute('DELETE FROM weekly_plans WHERE plan_id=?', (plan_id,))
            if getattr(request.state,'resource_initial_dispatch',False):
                request.state.resource_initial_revision=revision(db)
        return {'ok': True}


    class MoveInput(BaseModel):
        staff_id: int | None = None
        day: date | None = None
        start_time: str | None = None
        locked: bool = True
        expected_preview: str | None = Field(default=None, pattern=r'^[a-f0-9]{64}$')


    def placement_task(db, task_id):
        task = db.execute("""SELECT t.*, a.is_active, a.intake_date FROM weekly_tasks t
            JOIN animals a ON a.id=t.animal_id WHERE task_id=?""", (task_id,)).fetchone()
        if not task:
            raise HTTPException(404, '找不到任務')
        if task['label'] not in schedule_catalog:
            raise HTTPException(422, '此任務類型未列入健康行政核對')
        if not task['is_active']:
            raise HTTPException(422, '動物已離所')
        if task['state'] != 'pending' or (task['day'] and task['day'] < today().isoformat()):
            raise HTTPException(409, '僅可移動尚未執行的任務')
        return task

    def placement_diagnostics(db, task, body):
        if body.staff_id is None:
            if body.day is not None or body.start_time is not None:
                raise HTTPException(422, '取消指派不可同時指定日期或時間')
            return None, None, []
        task_id=task['task_id']
        if body.day is None or body.start_time is None or body.day < today():
            raise HTTPException(422, '請指定今天或未來的日期及開始時間')
        days = week_days(body.day)
        day, start = body.day.isoformat(), slot(body.start_time)
        blockers=[]
        def block(rule_id, status, reason, expected, actual):
            blockers.append({'http_status':status, **rule_finding(
                rule_id,'hard','task',task_id,expected,actual,reason)})
        if not earliest_allows(task,day):
            block('SCHEDULE.EARLIEST',422,'不可早於任務最早可安排日期',task['earliest'],day)
        _, shifts = shifts_for(db, days)
        key = body.staff_id, day
        shift = shifts.get(key)
        length = task['quarters']
        if shift and staff_leave.overlaps(shift,start,start+length,slot):
            block('SCHEDULE.LEAVE',422,'與請假時段重疊','outside leave',[start,start+length])
        if shift and any(start<hi and start+length>lo for lo,hi in legacy.shift_break_windows(shift,include_leave=False)):
            block('SCHEDULE.BREAK',422,'與休息時間重疊','outside break',[start,start+length])
        if not shift or not eligible(task, shift, day) or not any(
            lo <= start and start + length <= hi for lo, hi in windows(shift)
        ):
            block('SCHEDULE.ELIGIBILITY',422,'技能、出勤或班表時段不符','eligible work window','not eligible')
        assignments = [t for t in tasks_for(db, days) if t['staff_id'] == body.staff_id and
                       t['task_id'] != task_id and t['day'] in days and t['state'] != 'cancelled']
        conflicts = assignment_conflicts(task_id,body.staff_id,day,start,length,assignments)
        if conflicts:
            block('SCHEDULE.OVERLAP',409,'該時間與既有任務重疊','no overlap',conflicts)
        used = length + sum(t['quarters'] for t in assignments if t['day'] == day)
        if shift and used > daily_limit(shift):
            block('SCHEDULE.DAILY_CAPACITY',409,'超出每日可用工時',daily_limit(shift),used)
        return day, start, blockers


    def check_placement(db, task_id, staff_id, day, start_time):
        task=placement_task(db,task_id)
        _, _, blockers=placement_diagnostics(db,task,MoveInput(staff_id=staff_id,day=day,start_time=start_time))
        return [item['reason'] for item in blockers]

    def placement_version(db, task_id, body, uid):
        payload = [revision(db), task_id, uid,
                   body.model_dump(mode='json',exclude={'expected_preview'})]
        return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest()

    @router.post('/tasks/{task_id}/placement-preview')
    def placement_preview(task_id: str, body: MoveInput, request: Request):
        # Snapshot read only; no migration/population or business writes.
        if request.state.user_id != 1:
            raise HTTPException(403,'此操作僅管理者可執行')
        with legacy.connect() as db:
            db.execute('PRAGMA query_only=ON')
            db.execute('BEGIN')
            task=placement_task(db,task_id)
            day,start,blockers=placement_diagnostics(db,task,body)
            version=placement_version(db,task_id,body,request.state.user_id)
            return {'operation':'unassign' if body.staff_id is None else 'assign',
                    'target':task_id,'before':placement(task),
                    'after':[body.staff_id,day,start],
                    'blockers':blockers,'confirmation_required':True,
                    'preview_version':version,'application_available':not blockers,
                    'preserved':['reports','clinical_records','task_identity']}

    @router.patch('/tasks/{task_id}/placement')
    def move(task_id: str, body: MoveInput, request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            migrate(db)
            task=placement_task(db,task_id)
            if body.expected_preview and body.expected_preview != placement_version(db,task_id,body,request.state.user_id):
                raise HTTPException(409,'指派預覽已變更，請重新預覽')
            day,start,blockers=placement_diagnostics(db,task,body)
            if blockers:
                raise HTTPException(blockers[0]['http_status'],blockers[0]['reason'])
            if body.staff_id is None:
                if task['staff_id'] is not None:
                    audit_task(db, task, request.state.user_id, 'unassign')
                    db.execute("""UPDATE weekly_tasks SET staff_id=NULL,day=NULL,start=NULL,locked=0,
                        reason='管理者取消指派' WHERE task_id=?""",(task_id,))
                    db.execute("INSERT INTO weekly_events(animal_id,event,task_id) VALUES (?,'task_unassigned',?)",(task['animal_id'],task_id))
                return {'ok': True}
            audit_task(db, task, request.state.user_id, 'assign')
            db.execute('UPDATE weekly_tasks SET staff_id=?,day=?,start=?,locked=?,reason=NULL WHERE task_id=?',
                       (body.staff_id, day, start, body.locked, task_id))
        return {'ok': True}


    class NewTask(BaseModel):
        animal_id: int
        label: str
        earliest: date
        due: date
        priority: int = Field(ge=0, le=4)
        note: OptionalNote = Field(default='', max_length=2000)


    @router.post('/tasks')
    def create_task(body: NewTask):
        catalog = schedule_catalog
        if body.label not in catalog or body.earliest < today() or body.due < body.earliest:
            raise HTTPException(422, '任務類型或允許日期無效')
        _, skill, hours, _ = catalog[body.label]
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            migrate(db)
            if not db.execute('SELECT 1 FROM animals WHERE id=? AND is_active=1', (body.animal_id,)).fetchone():
                raise HTTPException(404, '找不到在所動物')
            populate(db, week_days(body.earliest))
            duplicate = db.execute("""SELECT task_id FROM weekly_tasks WHERE animal_id=? AND label=?
                AND state IN ('pending','in_progress') ORDER BY earliest LIMIT 1""", (body.animal_id, body.label)).fetchone()
            if duplicate:
                db.execute('INSERT OR IGNORE INTO weekly_new_tasks VALUES (?)', (duplicate['task_id'],))
                db.execute('UPDATE weekly_tasks SET priority=min(priority,?),note=? WHERE task_id=?',
                           (body.priority, body.note, duplicate['task_id']))
                db.execute('INSERT INTO weekly_events(animal_id,event,task_id) VALUES (?,?,?)',
                           (body.animal_id,'task_updated',duplicate['task_id']))
                return {'task_id': duplicate['task_id']}
            task_id = uuid4().hex
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,note)
                VALUES (?,?,?,?,?,?,?,?,?)""", (task_id, body.animal_id, body.label, skill,
                body.priority, quarters(hours), body.earliest.isoformat(), body.due.isoformat(), body.note))
            db.execute('INSERT INTO weekly_events(animal_id,event,task_id) VALUES (?,?,?)',
                       (body.animal_id,'urgent_task' if body.priority<=1 else 'task_created',task_id))
            db.execute('INSERT INTO weekly_new_tasks VALUES (?)', (task_id,))
        return {'task_id': task_id}


    from photo_analysis import PhotoAnalysisInput, analyze_input, analyze, HEALTH_LABELS

    @router.post('/tasks/{task_id}/photo-analysis')
    def task_photo_analysis(task_id: str, body: PhotoAnalysisInput, request: Request):
        with legacy.connect() as db:
            migrate(db)
            sid = staff_identity(db, request)
            task = db.execute("""SELECT t.*,a.is_active FROM weekly_tasks t
                JOIN animals a ON a.id=t.animal_id WHERE t.task_id=?""", (task_id,)).fetchone()
            if not task or (sid is not None and task['staff_id'] != sid):
                raise HTTPException(404, '找不到可分析的任務')
            if (task['label'] not in HEALTH_LABELS or not task['is_active'] or
                task['state'] not in ('pending','in_progress') or not task['day'] or
                task['day'] > today().isoformat()):
                raise HTTPException(409, '此任務目前不可分析照片')
        return analyze_input(legacy.connect, body, 'care')

    @router.get('/animals/{animal_id}/photos')
    def animal_photos(animal_id: int, request: Request):
        with legacy.connect() as db:
            migrate(db)
            sid = staff_identity(db, request)
            records = db.execute("""SELECT p.photo_id,p.task_id,p.staff_id,p.uploaded_at,t.label,r.note,r.result
                FROM task_photos p JOIN weekly_tasks t ON t.task_id=p.task_id
                JOIN weekly_reports r ON r.task_id=p.task_id
                WHERE p.animal_id=? AND (? IS NULL OR p.staff_id=?)
                ORDER BY p.uploaded_at DESC,p.photo_id LIMIT 100""", (animal_id,sid,sid)).fetchall()
            return [dict(r) for r in records]

    class PhotoCompareInput(BaseModel):
        previous_id: str = Field(min_length=1, max_length=100)
        current_id: str = Field(min_length=1, max_length=100)

    @router.post('/animals/{animal_id}/photo-compare')
    def compare_animal_photos(animal_id: int, body: PhotoCompareInput, request: Request):
        from care_photos import read
        if body.previous_id == body.current_id:
            raise HTTPException(422, '請選擇兩張不同照片')
        with legacy.connect() as db:
            migrate(db)
            if staff_identity(db, request) is not None:
                raise HTTPException(403, '僅管理者可比較歷史照片')
            records = [db.execute('SELECT storage_key FROM task_photos WHERE animal_id=? AND photo_id=?',
                (animal_id, photo_id)).fetchone() for photo_id in (body.previous_id,body.current_id)]
            if not all(records):
                raise HTTPException(404, '找不到照片')
        return analyze(legacy.connect, [read(r['storage_key']) for r in records], 'compare_old_new')

    class ReportInput(BaseModel):
        result: str
        note: OptionalNote = Field(default='', max_length=4000)
        administered_date: date | None = None
        photos: list[str] = Field(default_factory=list, max_length=4)
        expected_day: date | None = None
        expected_preview: str | None = Field(default=None,pattern=r'^[a-f0-9]{64}$')


    def report_preview_version(db, task, body, uid):
        aid=task['animal_id']
        # Include the report/stay incarnations and source evidence, not just
        # mutable task ID. No raw note or evidence is returned to clients.
        evidence={}
        for table in ('weekly_task_instances','weekly_report_instances','weekly_recovery_stays','weekly_care_facts','weekly_clinical_versions'):
            evidence[table]=rows(db,f'SELECT * FROM {table} WHERE animal_id=? ORDER BY rowid',(aid,))
        payload=[revision(db),uid,task['task_id'],evidence,
                 body.model_dump(mode='json',exclude={'expected_preview'})]
        return hashlib.sha256(json.dumps(payload,sort_keys=True,default=str,separators=(',',':')).encode()).hexdigest()

    def report_preview_snapshot(db, aid):
        # Deliberately exclude other employees' placements, notes and photos.
        return {'fields':dict(db.execute('SELECT health_status,vaccinated,dewormed,sterilized FROM animals WHERE id=?',(aid,)).fetchone()),
                'tasks':rows(db,'SELECT task_id,label,state,earliest,due FROM weekly_tasks WHERE animal_id=? ORDER BY task_id',(aid,)),
                'clinical_counts':{table:db.execute(f'SELECT COUNT(*) FROM {table} WHERE animal_id=?',(aid,)).fetchone()[0]
                    for table in ('vaccination_records','deworming_events')},
                'report_count':db.execute('SELECT COUNT(*) FROM weekly_report_instances WHERE animal_id=?',(aid,)).fetchone()[0]}

    @router.post('/tasks/{task_id}/report-preview')
    def report_preview(task_id: str,body: ReportInput,request: Request):
        # Photos have an external storage side effect and are intentionally
        # excluded from this SQL-only simulation.
        if body.photos:
            raise HTTPException(422,'含照片回報請使用原工作台確認流程')
        with legacy.lock,legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            staff_id=staff_identity(db,request)
            task=db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(task_id,)).fetchone()
            if not task:
                raise HTTPException(404,'找不到任務')
            if staff_id is None or task['staff_id']!=staff_id:
                raise HTTPException(403,'只能回報自己的任務')
            version=report_preview_version(db,task,body,request.state.user_id)
            before=report_preview_snapshot(db,task['animal_id'])
            db.execute('SAVEPOINT report_preview')
            try:
                # Same business writer, no migration, no photos, no commit.
                report_in_transaction(db,task_id,body.model_copy(update={'expected_preview':None}),request)
                after=report_preview_snapshot(db,task['animal_id'])
            finally:
                db.execute('ROLLBACK TO report_preview')
                db.execute('RELEASE report_preview')
            old={r['task_id']:r for r in before['tasks']}
            new={r['task_id']:r for r in after['tasks']}
            created=[{k:v for k,v in r.items() if k!='task_id'} for tid,r in new.items() if tid not in old]
            changed=[{'label':r['label'],'before':old[tid]['state'],'after':r['state']}
                     for tid,r in new.items() if tid in old and r['state']!=old[tid]['state']]
            return {'operation':'report','task_id':task_id,'preview_version':version,
                    'confirmation_required':True,'before_fields':before['fields'],'after_fields':after['fields'],
                    'new_tasks':created,'state_changes':changed,
                    'clinical_count_delta':{k:after['clinical_counts'][k]-v for k,v in before['clinical_counts'].items()},
                    'report_count_delta':after['report_count']-before['report_count'],
                    'external_side_effects':False,'generated_ids_provisional':True}

    @router.post('/tasks/{task_id}/report')
    def report(task_id: str, body: ReportInput, request: Request):
        from care_photos import new_local_photo_writes
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            migrate(db)
            with new_local_photo_writes(db,commit_on_success=bool(body.photos)) as save_photo:
                return report_in_transaction(db,task_id,body,request,save_photo=save_photo)

    def report_in_transaction(db, task_id, body, request, *, save_photo=None):
        staff_id = staff_identity(db, request)
        task = db.execute("""SELECT t.*, a.intake_date, a.is_active FROM weekly_tasks t
            JOIN animals a ON a.id=t.animal_id WHERE task_id=?""", (task_id,)).fetchone()
        if not task:
            raise HTTPException(404, '找不到任務')
        if staff_id is None or staff_id != task['staff_id']:
            raise HTTPException(403, '只能回報自己的任務')
        if body.expected_preview:
            if body.photos:
                raise HTTPException(422,'照片不屬於此預覽範圍')
            if body.expected_preview!=report_preview_version(db,task,body,request.state.user_id):
                raise HTTPException(409,'回報影響預覽已失效，請重新預覽')
        prior=db.execute('SELECT result,note FROM weekly_reports WHERE task_id=?',(task_id,)).fetchone()
        if prior:
            if prior['result']!=body.result or prior['note']!=body.note:
                raise HTTPException(409,'已有不同回報，請先核對原紀錄')
            return {'ok': True}
        if body.expected_day is not None and (task['day']!=body.expected_day.isoformat() or body.expected_day!=today()):
            raise HTTPException(409,'任務日期已變動，請重新查詢')
        if db.execute('SELECT 1 FROM weekly_tasks WHERE task_id=?', (f'carry:{task_id}',)).fetchone():
            raise HTTPException(409, '逾期任務已重新入池，請使用新的指派回報')
        if (not task['is_active'] or not task['day'] or task['day'] > today().isoformat()
            or (task['reason']=='任務延遲' and not earliest_allows(task,task['day']))
            or task['state'] not in ('pending','in_progress')):
            raise HTTPException(409, '此任務目前不可回報')
        label, result, animal_id = task['label'], body.result, task['animal_id']
        if label not in schedule_catalog:
            raise HTTPException(422, '此任務類型已停用')
        if result not in care.allowed(label):
            raise HTTPException(422,'回報選項不適用：'+care.outcomes(label))
        date_rule=care.report_date_rule(label,body.administered_date,today())
        if date_rule:
            message='實際施打日期不可晚於今日' if date_rule=='REPORT.DOSE_DATE_FUTURE' else '實際施打日期不適用於此任務'
            raise HTTPException(422,message,headers={'X-Rule-ID':date_rule})
        try:
            reversal.recovery.check_rereport(db,task_id,task['intake_date'],result,care.next_task(label,result,from_surgery=reversal.from_surgery(db,task_id)))
        except ValueError as exc: raise HTTPException(409,str(exc)) from exc
        before_effects = reversal.snapshot(db,animal_id)
        historical_replay=reversal.completed_replay(db,task_id,result)
        if historical_replay and body.administered_date is not None:
            effects=historical_replay.get('effects')
            previous=json.loads(effects['after_payload']) if effects else {}
            if not any(r['administered_date']==body.administered_date.isoformat()
                       for r in previous.get('vaccination_records',[])):
                raise HTTPException(409,'後續任務已完成，若要變更原施打日期，請先由管理者核對醫療紀錄')
        if not historical_replay and label=='更新疫苗紀錄' and result=='done':
            dose=body.administered_date
            if dose is None and not db.execute("SELECT 1 FROM vaccination_records WHERE animal_id=? AND vaccine_type='general' AND administered_date IS NOT NULL AND next_due_date IS NOT NULL",(animal_id,)).fetchone():
                raise HTTPException(422,'缺少可信施打日期；請提供實際施打日期，不可假設為今天')
            if dose is not None:
                db.execute("""INSERT OR IGNORE INTO vaccination_records(animal_id,administered_date,next_due_date)
                    VALUES (?,?,?)""",(animal_id,dose.isoformat(),legacy.month_after(dose,12).isoformat()))
            db.execute("UPDATE animals SET vaccinated='yes' WHERE id=?",(animal_id,))
        if not historical_replay and label in ('更新驅蟲狀態','更新驅蟲紀錄') and result=='done':
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=?",(animal_id,))
        if not historical_replay and label=='更新絕育狀態' and result=='done':
            db.execute("UPDATE animals SET sterilized='yes' WHERE id=?",(animal_id,))
        if not historical_replay and label in ('基礎驅蟲','補做驅蟲') and result == 'done':
            db.execute("""INSERT OR IGNORE INTO deworming_events
                (animal_id,intake_date,completed_date) VALUES (?,?,?)""",
                (animal_id, task['intake_date'], today().isoformat()))
            db.execute("UPDATE animals SET dewormed='yes' WHERE id=?", (animal_id,))
        if not historical_replay and ((label == '確認疫苗紀錄' and result == 'yes') or (label == '疫苗施打' and result == 'done')):
            # Confirming a prior injection need not invent an unknown historical date.
            # Completing an administration task records today's dose unless an explicit date is supplied.
            dose = body.administered_date or (today() if label == '疫苗施打' else None)
            if dose is not None:
                if not db.execute("""SELECT 1 FROM vaccination_records
                    WHERE animal_id=? AND vaccine_type='general' AND administered_date=?""", (animal_id, dose.isoformat())).fetchone():
                    db.execute("""INSERT INTO vaccination_records (animal_id,administered_date,next_due_date)
                        VALUES (?,?,?)""", (animal_id, dose.isoformat(), legacy.month_after(dose,12).isoformat()))
            db.execute("UPDATE animals SET vaccinated='yes' WHERE id=?", (animal_id,))
        health_result={'recovered':'healthy','abnormal':'needs_review','worsening':'needs_review'}.get(result,result)
        if result in ('abnormal','worsening'):
            previous=db.execute('SELECT health_status FROM animals WHERE id=?',(animal_id,)).fetchone()[0]
            if previous in ('sick','injured','serious'):health_result=previous
        if not historical_replay and health_result in ('healthy','sick','injured','needs_review'):
            old_status = db.execute('SELECT health_status FROM animals WHERE id=?', (animal_id,)).fetchone()[0]
            db.execute('UPDATE animals SET health_status=? WHERE id=?', (health_result, animal_id))
            if old_status != health_result:
                event_id = db.execute('SELECT MAX(id) FROM weekly_events WHERE animal_id=?', (animal_id,)).fetchone()[0]
                db.execute('INSERT OR REPLACE INTO weekly_health_report_baseline VALUES (?,?,?)',
                           (task_id,old_status,event_id))
        if body.photos:
            from care_photos import save, validate
            from clip_intake import task_vectors,store_task_photo
            images = [validate(encoded) for encoded in body.photos]
            vectors=task_vectors(images)
            for image,vector in zip(images,vectors):
                key = (save_photo or save)(image)
                pid=uuid4().hex
                db.execute('INSERT INTO task_photos VALUES (?,?,?,?,?,?)',
                           (pid, task_id, animal_id, staff_id, datetime.now(TAIPEI).isoformat(), key))
                store_task_photo(db,pid,animal_id,image,vector)
        if result in care.ISSUE_RESULTS:
            prior_issue=(historical_replay.get('issue') or {}) if historical_replay else {}
            db.execute('INSERT INTO weekly_issues(task_id,animal_id,note,resolved_at) VALUES (?,?,?,?)',
                       (task_id,animal_id,body.note,prior_issue.get('resolved_at')))
        db.execute('INSERT INTO weekly_reports VALUES (?,?,?,?,?)',
                   (task_id, staff_id, result, body.note, datetime.now(TAIPEI).isoformat()))
        try: reversal.report_history.record_submission(db,task_id,animal_id,task['intake_date'],request.state.user_id)
        except ValueError as exc: raise HTTPException(409,str(exc)) from exc
        db.execute("UPDATE weekly_tasks SET state='done' WHERE task_id=?", (task_id,))
        surgery_parent=reversal.from_surgery(db,task_id)
        retry_label=care.next_task(label,result,from_surgery=surgery_parent)
        if retry_label:
            existing=db.execute("""SELECT task_id FROM weekly_tasks WHERE animal_id=? AND label=?
                AND state IN ('pending','in_progress') AND NOT EXISTS (SELECT 1 FROM weekly_tasks c WHERE c.task_id='carry:'||weekly_tasks.task_id)
                ORDER BY earliest,task_id LIMIT 1""",(animal_id,retry_label)).fetchone()
            retained=reversal.retained(db,task_id,retry_label,result)
            if retained or existing:
                reversal.link(db,task_id,retained or existing['task_id'])
            else:
                _,skill,hours,urgent=legacy.TASK_CATALOG[retry_label]
                earliest=today().isoformat()
                if result in ('failed','defer','improving','not_recovered') and retry_label==label:
                    earliest=(today()+timedelta(days=1)).isoformat()
                child_id=reversal.child_id(db,task_id)
                db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,note)
                    VALUES (?,?,?,?,?,?,?,?,?)""",(child_id,animal_id,retry_label,skill,
                    0 if urgent else 3,quarters(hours),earliest,earliest,body.note))
                reversal.link(db,task_id,child_id,created=True)
        if label=='更新疫苗紀錄' and result=='done':
            latest=db.execute("""SELECT * FROM vaccination_records WHERE animal_id=? AND vaccine_type='general'
                AND next_due_date IS NOT NULL ORDER BY administered_date DESC,id DESC LIMIT 1""",(animal_id,)).fetchone()
            if latest:
                due=latest['next_due_date']
                _,skill,hours,_=legacy.TASK_CATALOG['疫苗施打']
                existing=db.execute("SELECT task_id FROM weekly_tasks WHERE animal_id=? AND label='疫苗施打' AND due=? AND state IN ('pending','in_progress')",(animal_id,due)).fetchone()
                retained=reversal.retained(db,task_id,'疫苗施打',result,due)
                if retained or existing:
                    reversal.link(db,task_id,retained or existing['task_id'])
                else:
                    child_id=reversal.child_id(db,task_id)
                    db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due)
                        VALUES (?,?, '疫苗施打',?,3,?,?,?)""",(child_id,animal_id,skill,quarters(hours),max(due,today().isoformat()),due))
                    reversal.link(db,task_id,child_id,created=True)
                    reversal.recovery.annual_vaccine_schedule.bind(db,task_id,child_id,latest)
        after_effects=reversal.snapshot(db,animal_id)
        reversal.save_effects(db,task_id,before_effects,after_effects)
        reversal.recovery.capture_effects(db,task_id,label,before_effects,after_effects,request.state.user_id)
        if label in care.RULES:
            db.execute('INSERT INTO weekly_events(animal_id,event) VALUES (?,?)',(animal_id,'task_report'))
        return {'ok': True}

    class WithdrawInput(BaseModel):
        mode: str = 'completion'
        reason: str = Field(default='',max_length=2000)
        acknowledge_downstream: bool = False
        preview_id: str | None = Field(default=None,max_length=64)
        idempotency_key: str | None = Field(default=None,min_length=1,max_length=128)
        correction_request_id: str | None = Field(default=None,max_length=64)

    @router.get('/tasks/{task_id}/withdraw-preview')
    def withdraw_preview(task_id: str, request: Request, mode: str='completion', preview_id: str|None=None):
        raise HTTPException(409,'已完成任務不可收回，請使用異常回報')

    @router.post('/tasks/{task_id}/withdraw-report')
    def withdraw_report(task_id: str, request: Request, body: WithdrawInput | None = None):
        raise HTTPException(409,'已完成任務不可收回，請使用異常回報')

    from recovery_routes import mount_recovery_routes
    mount_recovery_routes(router,legacy,staff_identity,migrate,reversal.recovery)

    @router.get('/tasks/{task_id}/photos/{photo_id}')
    def photo(task_id: str, photo_id: str, request: Request):
        from care_photos import read
        with legacy.connect() as db:
            migrate(db)
            sid = staff_identity(db, request)
            image = db.execute('SELECT * FROM task_photos WHERE task_id=? AND photo_id=?', (task_id,photo_id)).fetchone()
            if not image or (sid is not None and image['staff_id'] != sid):
                raise HTTPException(404, '找不到照片')
        return Response(read(image['storage_key']), media_type='image/jpeg',
                        headers={'Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff'})

    class TaskEvent(BaseModel):
        event: str
        earliest: date | None = None

    @router.post('/tasks/{task_id}/event')
    def task_event(task_id: str, body: TaskEvent, request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            migrate(db)
            task = db.execute('SELECT * FROM weekly_tasks WHERE task_id=?', (task_id,)).fetchone()
            if body.event == 'reset_start':
                if not task or task['state'] != 'in_progress':
                    raise HTTPException(409, '僅可復原誤標為執行中的任務')
                if db.execute('SELECT 1 FROM weekly_reports WHERE task_id=?',(task_id,)).fetchone():
                    raise HTTPException(409, '已有回報，請先核對回報紀錄')
                if not db.execute('SELECT 1 FROM animals WHERE id=? AND is_active=1',(task['animal_id'],)).fetchone():
                    raise HTTPException(409, '動物已離所')
                audit_task(db, task, request.state.user_id, 'reset_start')
                db.execute("UPDATE weekly_tasks SET state='pending' WHERE task_id=?",(task_id,))
                db.execute("INSERT INTO weekly_events(animal_id,event,task_id) VALUES (?,'task_start_reset',?)",(task['animal_id'],task_id))
                return {'ok': True}
            if not task or task['state'] != 'pending':
                raise HTTPException(409, '此任務已開始、已結束或不存在')
            if not db.execute('SELECT 1 FROM animals WHERE id=? AND is_active=1',(task['animal_id'],)).fetchone():
                raise HTTPException(409, '動物已離所')
            if body.event == 'start' and task['day'] == today().isoformat() and task['staff_id'] is not None:
                # A delayed/imported pending placement may still show its old
                # date; marking it started would freeze an illegal placement.
                if not earliest_allows(task,task['day']):
                    raise HTTPException(409,'不可早於任務最早可安排日期')
                if task['start'] is None:
                    raise HTTPException(409,'任務缺少合法指派時段，請先重新安排')
                _,_,blockers=placement_diagnostics(db,placement_task(db,task_id),
                    MoveInput(staff_id=task['staff_id'],day=task['day'],start_time=clock(task['start'])))
                if blockers:
                    raise HTTPException(409,blockers[0]['reason'])
                audit_task(db,task,request.state.user_id,'start')
                db.execute("UPDATE weekly_tasks SET state='in_progress' WHERE task_id=?", (task_id,))
            elif body.event == 'delay' and body.earliest and body.earliest >= today() and not task['recurring'] and not task['locked']:
                audit_task(db,task,request.state.user_id,'delay')
                db.execute("""UPDATE weekly_tasks SET earliest=?,
                    reason='任務延遲' WHERE task_id=?""",
                    (body.earliest.isoformat(),task_id))
            else:
                raise HTTPException(422, '此事件不適用，或任務已手動鎖定')
            db.execute('INSERT INTO weekly_events(animal_id,event,task_id) VALUES (?,?,?)', (task['animal_id'],body.event,task_id))
        return {'ok':True}

    @router.post('/tasks/{task_id}/resolve')
    def resolve(task_id: str, request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            migrate(db)
            task=db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(task_id,)).fetchone()
            issue=db.execute('SELECT * FROM weekly_issues WHERE task_id=?',(task_id,)).fetchone()
            if not task or not issue or issue['resolved_at']:
                raise HTTPException(404, '找不到未解決異常')
            audit_task(db,task,request.state.user_id,'resolve_issue',{'issue':dict(issue)})
            changed = db.execute('UPDATE weekly_issues SET resolved_at=? WHERE task_id=? AND resolved_at IS NULL',
                                 (datetime.now(TAIPEI).isoformat(),task_id)).rowcount
            if changed != 1:
                raise HTTPException(404, '找不到未解決異常')
            db.execute("""INSERT INTO weekly_events(animal_id,event)
                SELECT animal_id,'issue_resolved' FROM weekly_issues WHERE task_id=?""", (task_id,))
        return {'ok': True}

    @router.post('/tasks/{task_id}/reopen-issue')
    def reopen_issue(task_id: str, request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            migrate(db)
            task = db.execute('SELECT * FROM weekly_tasks WHERE task_id=?',(task_id,)).fetchone()
            issue = db.execute('SELECT * FROM weekly_issues WHERE task_id=?',(task_id,)).fetchone()
            if not task or not issue or not issue['resolved_at']:
                raise HTTPException(409, '找不到已結案問題')
            audit_task(db, task, request.state.user_id, 'reopen_issue', {'issue':dict(issue)})
            db.execute('UPDATE weekly_issues SET resolved_at=NULL WHERE task_id=?',(task_id,))
            db.execute("INSERT INTO weekly_events(animal_id,event) VALUES (?,'issue_reopened')",(task['animal_id'],))
        return {'ok':True}

    def ensure_weekly_schema():
        # Reusable initializer for fresh, isolated databases; no legacy
        # assignments are imported before the actual staff records are ready.
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            migrate(db, import_legacy=False)
    legacy.ensure_weekly_schema = ensure_weekly_schema
    legacy.staff_impact_version = staff_impact_version
    ensure_weekly_schema()
    from shelter_chat import mount as mount_chat
    chat_router=mount_chat(legacy, staff_identity, today, week_days, shifts_for, daily_limit, tasks_for)
    legacy.app.include_router(chat_router)
    from smart_tools import mount as mount_smart
    smart_router=mount_smart(legacy, populate, week_days, schedule_catalog, quarters)
    legacy.app.include_router(smart_router)
    from chat_agent import mount as mount_agent
    read_chat=next(r.endpoint for r in chat_router.routes if r.path=='/api/chat')
    command=next(r.endpoint for r in smart_router.routes if r.path=='/api/smart/command')
    check=next(r.endpoint for r in smart_router.routes if r.path=='/api/smart/check')
    legacy.app.include_router(mount_agent(legacy,read_chat,command,check,
        check_placement=check_placement,schedule_preview=build_preview,cancel_schedule_session=cancel_chat_session,
        apply_staff_report=lambda db,tid,payload,request:report_in_transaction(db,tid,ReportInput(**payload),request)))
    return router
