from collections import defaultdict
from datetime import date
import math
import os
import time
from fastapi import HTTPException
from local_schedule_policy import backlog_snapshot
INACTIVE={'done','cancelled'}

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

def solve(tasks, workers, shifts, days, priority_policy='coverage_first', time_limit=None, diagnostics=None, *, local_stability=False, frozen_pending=(), leave_start_floor=None, today, placement, fixed_task, eligible, windows, daily_limit):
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
    threads=os.getenv('SHELTER_SOLVER_THREADS','4')
    if threads not in ('1','4'):raise ValueError('Solver threads must be 1 or 4')
    solver.parameters.num_search_workers = int(threads)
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
