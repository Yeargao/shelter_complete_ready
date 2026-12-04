"""Classify staff event provenance without guessing dates for legacy events."""
from datetime import date
import hashlib
import json
import time



def local_schedule_enabled():
    """Opt-in for isolated research; operational local scheduling is paused."""
    import os
    return os.getenv('SHELTER_ENABLE_LOCAL_SCHEDULING', '0') == '1'

def staff_event_scope(events):
    """Return (unscoped staff IDs, exact staff/day pairs).

    Only canonical dates on daily shift/leave events narrow the scope. An
    undated or malformed legacy event, or a staff-wide change, remains broad.
    An exact event never narrows a separate broad event for the same employee.
    """
    broad = set()
    dated = set()
    for event in events or ():
        staff_id = event.get('staff_id')
        if staff_id is None:
            continue
        raw_day = event.get('shift_day')
        if event.get('event') in ('shift', 'leave') and isinstance(raw_day, str):
            try:
                canonical = date.fromisoformat(raw_day).isoformat()
            except ValueError:
                pass
            else:
                if raw_day == canonical:
                    dated.add((staff_id, canonical))
                    continue
        broad.add(staff_id)
    return broad, dated


# Only event writers which modify one task without changing care dependencies
# may narrow the legacy animal scope. Other kinds remain conservative.
EXACT_TASK_EVENTS = frozenset(('task_created', 'urgent_task', 'task_updated',
                              'task_unassigned', 'start', 'delay', 'task_start_reset'))


def task_event_scope(events, tasks):
    """Return broad animal IDs and exact task IDs from source-backed events."""
    animals, exact = set(), set()
    by_id = {task['task_id']: task for task in tasks}
    for event in events or ():
        aid, tid = event.get('animal_id'), event.get('task_id')
        if aid is None:
            continue
        if (event.get('event') in EXACT_TASK_EVENTS and isinstance(tid, str) and tid
                and (tid not in by_id or by_id[tid]['animal_id'] == aid)):
            exact.add(tid)
        else:
            animals.add(aid)
    return animals, exact


def backlog_snapshot(tasks, placement):
    """Fingerprint fully unassigned, nonurgent work actually seen at apply.

    Changed scheduling fields invalidate the old-backlog classification. An
    absent/legacy baseline does not establish that any work is old.
    """
    fields = ('animal_id', 'label', 'skill', 'priority', 'quarters', 'earliest',
              'due', 'recurring', 'state', 'locked', 'is_active')
    return {t['task_id']: hashlib.sha256(json.dumps([t.get(k) for k in fields],
                ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()
            for t in tasks if t['state'] == 'pending' and t['is_active']
            and not t['locked'] and t.get('priority', 0) > 1
            and tuple(placement(t)) == (None, None, None)}


def local_unresolved_tasks(movable, affected, after, placement, frozen_pending=()):
    """Require repair of affected work; allow unchanged unrelated old lateness.

    A frozen task must not be moved. This check is not a hard-constraint
    validator: the existing solver still models fixed placements and capacity.
    """
    unresolved = []
    for task in movable:
        tid = task['task_id']
        before = tuple(placement(task))
        final = tuple(after.get(tid, before))
        if any(value is None for value in final):
            # Only a proven old, fully unassigned and unchanged task may
            # stay in the backlog. Partial placement always fails closed.
            if not (tid in frozen_pending and tid not in affected
                    and before == final == (None, None, None)):
                unresolved.append(task)
        elif tid not in affected:
            # Preserve frozen placements. Existing lateness remains visible in
            # schedule_quality without independently failing a separate repair.
            if final != before:
                unresolved.append(task)
        elif task['due'] and final[1] > task['due']:
            unresolved.append(task)
    return unresolved


def current_conflicts(tasks, shifts, placement, fixed_task, eligible, windows,
                      daily_limit, earliest_allows, today):
    """Read-only validation of the existing schedule using authoritative rules.

    Returns IDs for invalid/overlapping/over-capacity placements. Unassigned
    pending work is handled by the repair seed, not this occupancy check.
    """
    occupied = {}
    invalid = set()
    for task in tasks:
        if task['state'] == 'cancelled':
            continue
        tid = task['task_id']
        length=task['quarters']
        if type(length) is not int or length <= 0:
            invalid.add(tid)
            continue
        sid, day, start = placement(task)
        if sid is None and day is None and start is None and not fixed_task(task):
            # Inconsistent imported locks or in-progress tasks are not a
            # movable pending backlog; never silently create a placement.
            if task['locked'] or task['state']=='in_progress':
                invalid.add(tid)
            continue
        if (type(sid) is not int or not isinstance(day,str) or type(start) is not int
                or not 0 <= start < start+length <= 96 or (sid, day) not in shifts):
            invalid.add(tid)
            continue
        shift = shifts[sid, day]
        historical = task['state'] == 'done' or day < today
        if not historical and (not eligible(task, shift, day)
                or (task['state'] == 'pending' and not earliest_allows(task, day))
                or not any(lo <= start and start + task['quarters'] <= hi for lo, hi in windows(shift))):
            invalid.add(tid)
        occupied.setdefault((sid, day), []).append((task, start, historical))
    for key, entries in occupied.items():
        total = sum(t['quarters'] for t, _, _ in entries)
        completed = sum(t['quarters'] for t, _, historic in entries if historic)
        limit = max(daily_limit(shifts[key]), completed)
        fixed = [t for t, _, _ in entries if fixed_task(t)]
        if total > limit:
            # Fixed occupancy is a boundary, not itself an error unless
            # fixed work alone exceeds the capacity. Repair movable occupants.
            if sum(t['quarters'] for t in fixed) > limit:
                invalid.update(t['task_id'] for t in fixed)
            invalid.update(t['task_id'] for t, _, _ in entries if not fixed_task(t))
        ordered = sorted(entries, key=lambda entry: (entry[1], entry[0]['task_id']))
        for i, (task, start, _) in enumerate(ordered):
            for other, other_start, _ in ordered[i+1:]:
                if other_start >= start + task['quarters']:
                    break
                if fixed_task(task) and fixed_task(other):
                    invalid.update((task['task_id'], other['task_id']))
                else:
                    invalid.update(t['task_id'] for t in (task, other) if not fixed_task(t))
    return invalid


def expansion_candidates(unresolved, affected, by_shift, shifts, today, earliest_allows,
                         eligible, windows, daily_limit, placement, *, movable_ids=None, deadline=None):
    """Rank occupants of concrete legal time slots or constrained daily capacity.

    A hypothetical slot that intersects an immovable task is not a candidate.
    Affected assignments may move within the current neighborhood. Capacity
    blockers need not overlap the candidate slot, but must consume its budget.
    These are candidate leads, not proof that relocation will be feasible.
    """
    ranked = {}
    def check_budget():
        if deadline is not None and time.monotonic() >= deadline:
            raise TimeoutError('Local boundary enumeration budget exhausted')
    for task in unresolved:
        check_budget()
        _, original_day, original_start = placement(task)
        for key, shift in shifts.items():
            check_budget()
            day = key[1]
            if day < today or not earliest_allows(task, day) or (task['due'] and day > task['due']):
                continue
            length = task['quarters']
            limit = daily_limit(shift)
            if not eligible(task, shift, day) or length <= 0 or length > limit:
                continue
            occupants = [b for b in by_shift.get(key, ()) if b['task_id'] not in affected]
            fixed = [b for b in occupants if movable_ids is not None and b['task_id'] not in movable_ids]
            movable = [b for b in occupants if b not in fixed]
            fixed_used = sum(b['quarters'] for b in fixed)
            if fixed_used + length > limit:
                continue
            used = sum(b['quarters'] for b in occupants)
            for lo, hi in windows(shift):
                for tick in range(lo, hi-length+1):
                    check_budget()
                    def overlaps(b):
                        start = placement(b)[2]
                        return start is None or (start < tick+length and tick < start+b['quarters'])
                    if any(overlaps(b) for b in fixed):
                        continue
                    blocking = [b for b in movable if overlaps(b)]
                    deficit = max(0, used + length - limit - sum(b['quarters'] for b in blocking))
                    # Capacity candidates are meaningful only when removing the
                    # overlapping tasks alone would not restore capacity.
                    capacity = [b for b in movable if b not in blocking] if deficit else []
                    for b in blocking + capacity:
                        tid = b['task_id']
                        distance = abs((date.fromisoformat(day)-date.fromisoformat(original_day)).days) if original_day else 0
                        rank = (distance, len(blocking) + int(bool(deficit)), b not in blocking,
                                abs(tick-original_start) if original_start is not None else 0, day, tid)
                        if tid not in ranked or rank < ranked[tid]:
                            ranked[tid] = rank
    return sorted(ranked, key=ranked.get)


def validate_candidate_changes(tasks, changes, placement, fixed_task, days, affected=None):
    """Validate identity, complete before/after, legal scope, and immutable state.

    No mutation; caller checks final resource constraints independently. Mock
    orchestration callers must supply the same before/after contract as solve.
    """
    by_id = {t['task_id']: t for t in tasks}
    after = {}
    if not isinstance(changes, (list, tuple)):
        return None
    for change in changes:
        if not isinstance(change, dict) or not isinstance(change.get('task_id'), str):
            return None
        tid = change['task_id']
        task = by_id.get(tid)
        if (task is None or tid in after or (affected is not None and tid not in affected)
                or task['locked'] or fixed_task(task) or task['state'] != 'pending'):
            return None
        before, final = change.get('before'), change.get('after')
        original=tuple(placement(task))
        if (not isinstance(before, (list, tuple)) or len(before)!=len(original)
                or any(type(a) is not type(b) or a!=b for a,b in zip(before,original))
                or not isinstance(final, (list, tuple)) or len(final) != 3):
            return None
        if any(v is None for v in final):
            if tuple(final) != (None, None, None):
                return None
        elif (not task['is_active'] or type(final[0]) is not int or final[1] not in days or type(final[2]) is not int
              or not 0 <= final[2] < 96):
            return None
        after[tid] = tuple(final)
    return after


def candidate_conflicts(tasks, after, shifts, placement, fixed_task, eligible, windows,
                        daily_limit, earliest_allows, today):
    """Evaluate the entire proposed placement, including unchanged occupants."""
    final = [dict(t, staff_id=after[t['task_id']][0], day=after[t['task_id']][1],
                  start=after[t['task_id']][2]) if t['task_id'] in after else t for t in tasks]
    return current_conflicts(final, shifts, placement, fixed_task, eligible, windows,
                             daily_limit, earliest_allows, today)
