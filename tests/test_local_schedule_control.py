"""Isolated control-flow regression using the candidate local_solve function.

This exercises the real candidate's orchestration with deterministic fake solver
responses. It does not exercise OR-Tools, database, browser or API behavior.
In a full checkout, extract the nested function from backend/weekly_schedule.py.
"""
import ast
from collections import defaultdict
import copy
from datetime import date
from pathlib import Path
import sys
import time
import unittest
from unittest.mock import Mock, patch

HERE = Path(__file__).resolve().parent
BACKEND = HERE.parent / 'backend'
if not (BACKEND / 'local_schedule_policy.py').exists():
    BACKEND = HERE
sys.path.insert(0, str(BACKEND))
from local_schedule_policy import (current_conflicts, expansion_candidates,
                                  local_unresolved_tasks, staff_event_scope, task_event_scope, backlog_snapshot, validate_candidate_changes, candidate_conflicts)

class HTTPException(Exception):
    def __init__(self, status_code):
        self.status_code = status_code

MON='2026-11-23'
TUE='2026-11-24'

def task(tid, staff, day=MON, start=36, *, quarters=2, locked=0, skill='a'):
    return {'task_id':tid, 'staff_id':staff, 'day':day, 'start':start,
            'animal_id':tid, 'quarters':quarters, 'locked':locked,
            'is_active':True, 'state':'pending', 'due':day or MON,
            'earliest':MON, 'skill':skill}

def shift(*, intervals=((36,48),), cap=12, skills=('a','b')):
    return {'intervals':intervals, 'cap':cap, 'skills':skills}

def placement(t): return t['staff_id'],t['day'],t['start']
def fixed_task(t): return t['day'] is not None and (t['locked'] or t['state'] in ('done','in_progress') or t['day'] < MON)
def eligible(t,s,d): return t['skill'] in s['skills'] and t['is_active']
def windows(s): return s['intervals']
def daily_limit(s): return s['cap']
def earliest_allows(t,d): return d >= t['earliest']
def today(): return date.fromisoformat(MON)

def candidate(solver):
    path=BACKEND/'weekly_schedule.py'
    if not path.exists(): path=HERE/'local_solve_excerpt.py'
    tree=ast.parse(path.read_text())
    functions=[node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name=='local_solve']
    assert len(functions)==1
    namespace=globals().copy()
    namespace['solve']=solver
    exec(compile(ast.fix_missing_locations(ast.Module(body=functions,type_ignores=[])),str(path),'exec'),namespace)
    return namespace['local_solve']

class ControlTests(unittest.TestCase):
    def setUp(self):
        self.tasks=[task('a',1),task('b',2,start=38),task('c',3,day=TUE)]
        self.shifts={(1,MON):shift(),(2,MON):shift(),(3,TUE):shift()}
        self.events=[]
        self.applied_backlog=None
        self.solver=Mock(side_effect=AssertionError('solver must not be called'))
    def run_local(self, budget=9):
        old=copy.deepcopy(self.tasks)
        result=candidate(self.solver)(self.tasks,{},self.shifts,[MON,TUE],'coverage_first',self.events,set(),budget,applied_backlog=self.applied_backlog)
        self.assertEqual(old,self.tasks)
        self.assertFalse(any(x['scope']=='global' for x in result[2]['solver_attempts']))
        return result
    def change(self, tid, after):
        return {'task_id':tid, 'before':placement(next(t for t in self.tasks if t['task_id']==tid)), 'after':after}
    def repair(self):
        self.shifts[1,MON]=shift(intervals=(),cap=0)
        self.events=[{'staff_id':1,'animal_id':None,'event':'leave','shift_day':MON}]
    def test_empty_no_solver(self):
        self.tasks=[]
        self.assertEqual(self.run_local()[1],'NO_CHANGE')
        self.solver.assert_not_called()
    def test_no_event_valid_schedule(self):
        changes,status,d=self.run_local()
        self.assertEqual((changes,status,d['no_change']),([], 'NO_CHANGE', True))
        self.solver.assert_not_called()
    def test_dated_leave_on_unoccupied_day(self):
        self.events=[{'staff_id':1,'animal_id':None,'event':'leave','shift_day':TUE}]
        self.assertEqual(self.run_local()[1],'NO_CHANGE')
        self.solver.assert_not_called()
    def test_dated_shift_change_valid_existing_placement(self):
        self.events=[{'staff_id':1,'animal_id':None,'event':'shift','shift_day':MON}]
        self.assertEqual(self.run_local()[1],'NO_CHANGE')
        self.solver.assert_not_called()
    def test_missing_baseline_does_not_solve(self):
        self.events=None
        _,status,d=self.run_local()
        self.assertEqual((status,d['fallback_reason']),('UNKNOWN','missing_applied_baseline'))
        self.solver.assert_not_called()
    def test_unknown_scope_does_not_solve(self):
        self.events=[{'staff_id':None,'animal_id':None,'event':'unknown'}]
        self.assertEqual(self.run_local()[2]['fallback_reason'],'unknown_event_scope')
        self.solver.assert_not_called()
    def test_all_affected_requires_explicit_global(self):
        self.repair(); self.tasks=self.tasks[:2]
        self.events.append({'staff_id':None,'animal_id':'b','event':'task_updated'})
        self.assertEqual(self.run_local()[2]['fallback_reason'],'all_movable_tasks_affected')
        self.solver.assert_not_called()
    def test_single_direct_repair_can_solve_locally(self):
        self.repair(); self.tasks=self.tasks[:1]
        self.solver=Mock(return_value=([self.change('a',(2,MON,36))],'FEASIBLE'))
        changes,status,d=self.run_local()
        self.assertEqual((status,d['initial_affected_count'],d['movable_count']),('FEASIBLE',1,1))
        self.assertEqual(len(changes),1)
        self.assertEqual(self.solver.call_count,1)
        self.assertEqual(d['solver_attempts'][0]['affected_task_ids'],['a'])
    def test_exact_task_event_does_not_select_sibling(self):
        self.tasks[1]['animal_id']='a'
        self.events=[{'animal_id':'a','staff_id':None,'event':'task_updated','task_id':'a'}]
        self.solver=Mock(return_value=([],'FEASIBLE'))
        _,status,d=self.run_local()
        self.assertEqual((status,d['initial_affected_count'],d['exact_event_task_ids']),('FEASIBLE',1,['a']))
        self.assertEqual(self.solver.call_args.args[0][1]['locked'],1)
    def test_known_old_backlog_is_frozen_and_visible(self):
        self.tasks.append(task('old',None,day=None,start=None))
        self.tasks[-1]['priority']=3
        self.applied_backlog=backlog_snapshot(self.tasks,placement)
        _,status,d=self.run_local()
        self.assertEqual((status,d['preserved_backlog_task_ids']),('NO_CHANGE',['old']))
        self.solver.assert_not_called()
        self.repair()
        self.solver=Mock(return_value=([self.change('a',(2,MON,36))],'FEASIBLE'))
        _,status,d=self.run_local()
        self.assertEqual((status,d['preserved_backlog_task_ids']),('FEASIBLE',['old']))
        self.assertEqual(self.solver.call_args.kwargs['frozen_pending'],{'old'})
        self.solver=Mock(return_value=([self.change('a',(2,MON,36)),
                                       self.change('old',(2,MON,42))],'FEASIBLE'))
        self.assertEqual(self.run_local()[2]['fallback_reason'],'local_result_validation_failed')
    def test_changed_or_unproven_backlog_not_frozen(self):
        self.tasks.append(task('old',None,day=None,start=None))
        self.tasks[-1]['priority']=3
        saved=backlog_snapshot(self.tasks,placement)
        for baseline in (None,{},saved):
            self.applied_backlog=baseline
            self.tasks[-1]['quarters']+=1
            self.solver=Mock(return_value=([self.change('old',(2,MON,40))],'FEASIBLE'))
            _,_,d=self.run_local()
            self.assertEqual(d['preserved_backlog_task_ids'],[])
            self.assertEqual(d['initial_affected_count'],1)
    def test_exact_event_reactivates_matching_backlog(self):
        self.tasks.append(task('old',None,day=None,start=None))
        self.tasks[-1]['priority']=3
        self.applied_backlog=backlog_snapshot(self.tasks,placement)
        self.events=[{'animal_id':'old','staff_id':None,'event':'task_updated','task_id':'old'}]
        self.solver=Mock(return_value=([self.change('old',(2,MON,40))],'FEASIBLE'))
        _,status,d=self.run_local()
        self.assertEqual((status,d['preserved_backlog_task_ids'],d['initial_affected_count']),('FEASIBLE',[],1))
    def test_fixed_conflict_not_unlocked(self):
        self.repair(); self.tasks[0]['locked']=1
        _,status,d=self.run_local()
        self.assertEqual((status,d['fallback_reason'],d['unresolved_task_ids']),('UNKNOWN','fixed_or_nonmovable_conflict',['a']))
        self.solver.assert_not_called()
    def test_direct_repair_keeps_boundary_and_uses_stability(self):
        self.repair(); self.solver=Mock(return_value=([self.change('a',(2,MON,36))],'FEASIBLE'))
        changes,status,d=self.run_local()
        self.assertEqual((status,d['initial_affected_count'],d['expanded_count']),('FEASIBLE',1,0))
        self.assertEqual([c['task_id'] for c in changes],['a'])
        self.assertEqual([t['locked'] for t in self.solver.call_args.args[0]],[0,1,1])
        self.assertTrue(self.solver.call_args.kwargs['local_stability'])
    def test_partial_windows_exact_overlap(self):
        self.shifts[1,MON]=shift(intervals=((36,38),(42,48)),cap=8)
        self.events=[{'staff_id':1,'animal_id':None,'event':'leave','shift_day':MON}]
        self.assertEqual(self.run_local()[1],'NO_CHANGE') # task ends at leave start
        self.tasks[0]['start']=37
        self.solver=Mock(return_value=([self.change('a',(1,MON,42))],'FEASIBLE'))
        self.assertEqual(self.run_local()[1],'FEASIBLE')
    def test_expands_one_blocker_without_global(self):
        self.repair(); self.shifts[2,MON]=shift(intervals=((38,40),),cap=2)
        self.shifts[3,MON]=shift(intervals=((36,38),),cap=2,skills=('b',))
        self.tasks[1]['skill']='b'
        self.solver=Mock(side_effect=[([self.change('a',(None,None,None))],'FEASIBLE'),
            ([self.change('a',(2,MON,38)),self.change('b',(3,MON,36))],'FEASIBLE')])
        _,status,d=self.run_local()
        self.assertEqual((status,d['expanded_count']),('FEASIBLE',1))
        self.assertEqual([a['affected_count'] for a in d['solver_attempts']],[1,2])
    def test_second_expansion(self):
        self.repair(); self.tasks.append(task('d',4,day=TUE)); self.tasks.append(task('e',5,day=TUE,skill='b'))
        self.shifts[4,TUE]=shift(); self.shifts[5,TUE]=shift(skills=('b',))
        # Make a and b repair candidates require same-day capacity from d.
        self.tasks[3].update(staff_id=4,day=MON,start=36,due=MON,skill='b')
        self.shifts[4,MON]=shift(intervals=((36,38),),cap=2)
        self.shifts[2,MON]=shift(intervals=((38,40),),cap=2)
        self.tasks[1]['skill']='b'
        self.shifts[5,MON]=shift(intervals=((40,42),),cap=2,skills=('b',))
        self.solver=Mock(side_effect=[([self.change('a',(None,None,None))],'FEASIBLE'),
            ([self.change('a',(None,None,None))],'FEASIBLE'),
            ([self.change('a',(2,MON,38)),self.change('b',(4,MON,36)),self.change('d',(5,MON,40))],'FEASIBLE')])
        _,status,d=self.run_local()
        self.assertEqual((status,d['expanded_count']),('FEASIBLE',2))
        self.assertEqual([a['affected_count'] for a in d['solver_attempts']],[1,2,3])
    def test_expansion_excludes_slots_blocked_by_fixed_tasks(self):
        self.repair()
        self.tasks[1]['locked']=1
        self.shifts[2,MON]=shift(intervals=((38,40),),cap=2)
        self.solver=Mock(return_value=([self.change('a',(None,None,None))],'FEASIBLE'))
        _,status,d=self.run_local()
        self.assertEqual(status,'UNKNOWN')
        self.assertEqual(d['expansion_skip_reason'],'no_candidate_boundary')
        self.assertEqual(d['candidate_boundary_count'],0)
        self.assertEqual(self.solver.call_count,1)
    def test_capacity_blocker_outside_slot_is_candidate(self):
        a=task('a',1,quarters=2)
        b=task('b',2,start=42,quarters=2)
        self.assertEqual(expansion_candidates([a],{'a'},{(2,MON):[b]},
            {(2,MON):shift(intervals=((36,38),(42,44)),cap=2)},MON,earliest_allows,
            eligible,windows,daily_limit,placement,movable_ids={'a','b'}),['b'])
        self.assertEqual(expansion_candidates([a],{'a'},{(2,MON):[b]},
            {(2,MON):shift(intervals=((36,38),(42,44)),cap=2)},MON,earliest_allows,
            eligible,windows,daily_limit,placement,movable_ids={'a'}),[])
    def test_unassigned_locked_or_started_tasks_fail_closed(self):
        for changes in ({'locked':1},{'state':'in_progress'}):
            with self.subTest(changes=changes):
                self.tasks[0].update(staff_id=None,day=None,start=None,locked=0,state='pending')
                self.tasks[0].update(changes)
                result=self.run_local()
                self.assertEqual(result[:2],([], 'UNKNOWN'))
                self.assertEqual(result[2]['fallback_reason'],'fixed_or_nonmovable_conflict')
                self.assertIn('a',result[2]['unresolved_task_ids'])
        self.solver.assert_not_called()

    def test_reject_candidate_stale_before_and_outside_window(self):
        self.repair()
        for change in (dict(self.change('a',(2,MON,36)),before=(9,MON,36)),
                       self.change('a',(2,'2026-12-01',36)),
                       self.change('a',(True,MON,36)),self.change('a',(2,MON,36.5)),
                       {'task_id':'a','after':(2,MON,36)}):
            with self.subTest(change=change):
                self.solver=Mock(return_value=([change],'FEASIBLE'))
                changes,status,d=self.run_local()
                self.assertEqual((changes,status,d['fallback_reason']),([], 'UNKNOWN','local_result_validation_failed'))
                self.assertEqual(self.solver.call_count,1)

    def test_reject_duplicate_candidate_changes(self):
        self.repair()
        self.solver=Mock(return_value=([self.change('a',(2,MON,36)),
                                       self.change('a',(2,MON,36))],'FEASIBLE'))
        changes,status,d=self.run_local()
        self.assertEqual((changes,status,d['fallback_reason']),([], 'UNKNOWN','local_result_validation_failed'))

    def test_reject_frozen_movement(self):
        self.repair();self.solver=Mock(return_value=([self.change('a',(2,MON,36)),self.change('b',(2,MON,40))],'FEASIBLE'))
        changes,status,d=self.run_local()
        self.assertEqual((changes,status,d['fallback_reason']),([], 'UNKNOWN','local_result_validation_failed'))
    def test_reject_overlapping_candidate(self):
        self.repair();self.solver=Mock(return_value=([self.change('a',(2,MON,38))],'FEASIBLE'))
        self.assertEqual(self.run_local()[2]['fallback_reason'],'local_result_validation_failed')
    def test_reject_capacity_candidate(self):
        self.repair();self.shifts[2,MON]=shift(cap=2)
        self.solver=Mock(return_value=([self.change('a',(2,MON,36))],'FEASIBLE'))
        self.assertEqual(self.run_local()[2]['fallback_reason'],'local_result_validation_failed')
    def test_unknown_never_publishes_partial(self):
        self.repair();self.solver=Mock(return_value=([self.change('a',(2,MON,36))],'UNKNOWN'))
        self.assertEqual(self.run_local()[:2],([], 'UNKNOWN'))
    def test_budget_exhausted(self):
        self.repair()
        with patch.object(time,'monotonic',side_effect=[0,10,10]):
            changes,status,d=self.run_local(1)
        self.assertEqual((changes,status,d['fallback_reason']),([], 'UNKNOWN','local_budget_exhausted'))
        self.solver.assert_not_called()
    def test_late_solver_incumbent_is_not_published(self):
        self.repair()
        self.solver=Mock(return_value=([self.change('a',(2,MON,36))],'FEASIBLE'))
        with patch.object(time,'monotonic',side_effect=[0,0,2,2]):
            changes,status,d=self.run_local(1)
        self.assertEqual((changes,status,d['fallback_reason']),([], 'UNKNOWN','local_budget_exhausted'))
        self.solver.assert_called_once()

    def test_expansion_deadline_and_invalid_task_duration(self):
        with patch.object(time,'monotonic',return_value=10):
            with self.assertRaises(TimeoutError):
                expansion_candidates([self.tasks[0]],{'a'},{},self.shifts,MON,earliest_allows,
                    eligible,windows,daily_limit,placement,deadline=10)
        for length in (0,-1,True,1.5):
            with self.subTest(length=length):
                self.tasks[0]['quarters']=length
                self.assertEqual(self.run_local()[2]['fallback_reason'],'invalid_task_duration')
        self.solver.assert_not_called()

    def test_candidate_before_requires_exact_typed_placement(self):
        self.repair()
        changed=self.change('a',(2,MON,36))
        changed['before']=(True,MON,36)
        self.solver=Mock(return_value=([changed],'FEASIBLE'))
        self.assertEqual(self.run_local()[2]['fallback_reason'],'local_result_validation_failed')

    def test_boundary_409_not_false_solver_infeasibility(self):
        self.repair();self.solver=Mock(side_effect=HTTPException(409))
        _,status,d=self.run_local()
        self.assertEqual(status,'UNKNOWN')
        self.assertTrue(all(x['status']=='BOUNDARY_REJECTED' for x in d['solver_attempts']))
    def test_non409_error_not_hidden(self):
        self.repair();self.solver=Mock(side_effect=HTTPException(500))
        with self.assertRaises(HTTPException): self.run_local()
    def test_capacity_overflow_detected_before_noop(self):
        self.tasks[1].update(staff_id=1,start=38)
        self.shifts[1,MON]=shift(cap=2)
        self.solver=Mock(return_value=([self.change('b',(2,MON,38))],'FEASIBLE'))
        _,status,d=self.run_local()
        self.assertEqual((status,d['initial_affected_count']),('FEASIBLE',2))

    def test_fixed_overlap_repairs_movable_only(self):
        self.tasks[0]['locked']=1
        self.tasks[1].update(staff_id=1,start=37)
        self.solver=Mock(return_value=([self.change('b',(2,MON,38))],'FEASIBLE'))
        _,status,d=self.run_local()
        self.assertEqual((status,d['initial_affected_count']),('FEASIBLE',1))
        self.assertEqual(self.solver.call_args.args[0][0]['locked'],1)
    def test_fixed_capacity_repairs_movable_only(self):
        self.tasks[0]['locked']=1
        self.tasks[1].update(staff_id=1,start=38)
        self.shifts[1,MON]=shift(cap=2)
        self.solver=Mock(return_value=([self.change('b',(2,MON,38))],'FEASIBLE'))
        _,status,d=self.run_local()
        self.assertEqual((status,d['initial_affected_count']),('FEASIBLE',1))

if __name__=='__main__':unittest.main()
