"""Deterministic regression for date-scoped scheduling events."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

BACKEND = Path(__file__).resolve().parents[1] / 'backend'
with patch.object(sys, 'path', [str(BACKEND), *sys.path]):
    from local_schedule_policy import staff_event_scope, local_unresolved_tasks, task_event_scope, backlog_snapshot


class StaffEventScopeTests(unittest.TestCase):
    def event(self, staff=1, kind='leave', day='2026-11-24'):
        return {'staff_id': staff, 'event': kind, 'shift_day': day}

    def test_single_day_does_not_select_other_days(self):
        broad, dated = staff_event_scope([self.event()])
        assignments = [(1, '2026-11-23'), (1, '2026-11-24'),
                       (1, '2026-11-25'), (2, '2026-11-24')]
        self.assertEqual([key for key in assignments if key[0] in broad or key in dated],
                         [(1, '2026-11-24')])

    def test_multiple_events_keep_exact_pairs(self):
        broad, dated = staff_event_scope([self.event(), self.event(kind='shift', day='2026-11-25'),
                                          self.event(staff=2), self.event()])
        self.assertEqual(broad, set())
        self.assertEqual(dated, {(1, '2026-11-24'), (1, '2026-11-25'), (2, '2026-11-24')})

    def test_undated_legacy_event_remains_broad(self):
        self.assertEqual(staff_event_scope([self.event(day=None)]), ({1}, set()))
        self.assertEqual(staff_event_scope([{'staff_id': 1, 'event': 'leave'}]), ({1}, set()))

    def test_invalid_and_noncanonical_dates_remain_broad(self):
        for day in ('2026-02-30', '20261124', '2026-W48-2', '', 20261124):
            with self.subTest(day=day):
                self.assertEqual(staff_event_scope([self.event(day=day)]), ({1}, set()))

    def test_staff_change_remains_broad_even_with_date_metadata(self):
        self.assertEqual(staff_event_scope([self.event(kind='staff_change')]), ({1}, set()))

    def test_broad_event_cannot_be_narrowed_by_exact_event(self):
        broad, dated = staff_event_scope([self.event(), self.event(kind='staff_change', day=None)])
        self.assertEqual((broad, dated), ({1}, {(1, '2026-11-24')}))
        self.assertTrue(1 in broad or (1, '2026-11-25') in dated)

    def test_animal_only_events_and_empty_input_do_not_create_staff_scope(self):
        for events in (None, [], [{'staff_id': None, 'animal_id': 3, 'event': 'urgent_task'}]):
            with self.subTest(events=events):
                self.assertEqual(staff_event_scope(events), (set(), set()))


class TaskEventScopeTests(unittest.TestCase):
    def test_legacy_and_dependent_events_remain_broad(self):
        tasks=[{'task_id':'a','animal_id':1},{'task_id':'b','animal_id':1}]
        event={'animal_id':1,'task_id':'a','event':'task_created'}
        self.assertEqual(task_event_scope([event],tasks),(set(),{'a'}))
        for variant in (dict(event,task_id=None),dict(event,task_id=''),
                        dict(event,event='task_unassigned',task_id=None),dict(event,event='task_report')):
            self.assertEqual(task_event_scope([variant],tasks),({1},set()))
        self.assertEqual(task_event_scope([event,dict(event,animal_id=2)],tasks),({2},{'a'}))
        self.assertEqual(task_event_scope([event,dict(event,task_id=None)],tasks),({1},{'a'}))
    def test_verified_placement_and_state_events_are_exact(self):
        tasks=[{'task_id':'a','animal_id':1},{'task_id':'b','animal_id':1}]
        for kind in ('task_unassigned','start','delay','task_start_reset'):
            event={'animal_id':1,'task_id':'a','event':kind}
            with self.subTest(kind=kind):
                self.assertEqual(task_event_scope([event],tasks),(set(),{'a'}))
                self.assertEqual(task_event_scope([dict(event,task_id=None)],tasks),({1},set()))
                self.assertEqual(task_event_scope([dict(event,animal_id=2)],tasks),({2},set()))

    def test_backlog_snapshot_excludes_urgent_partial_locked_and_inactive(self):
        task={'task_id':'old','animal_id':1,'state':'pending','is_active':1,'locked':0,
              'priority':3,'staff_id':None,'day':None,'start':None,'quarters':2}
        def placement(t):return t['staff_id'],t['day'],t['start']
        saved=backlog_snapshot([task],placement)
        self.assertEqual(set(saved),{'old'})
        for variant in (dict(task,priority=1),dict(task,staff_id=1),dict(task,locked=1),dict(task,is_active=0)):
            self.assertEqual(backlog_snapshot([variant],placement),{})
        self.assertNotEqual(saved,backlog_snapshot([dict(task,quarters=3)],placement))
        self.assertEqual(local_unresolved_tasks([task],set(),{},placement,{'old'}),[])
        self.assertEqual(local_unresolved_tasks([task],{'old'},{},placement,{'old'}),[task])
        self.assertEqual(local_unresolved_tasks([task],set(),{},placement),[task])


class LocalQualityTests(unittest.TestCase):
    @staticmethod
    def placement(task):
        return task['staff_id'], task['day'], task['start']

    def setUp(self):
        self.late = {'task_id': 'old-late', 'due': '2026-11-23',
                     'staff_id': 1, 'day': '2026-11-24', 'start': 36}
        self.repair = {'task_id': 'repair', 'due': '2026-11-25',
                       'staff_id': 2, 'day': '2026-11-24', 'start': 36}
        self.tasks = [self.late, self.repair]

    def check(self, affected, after):
        return [task['task_id'] for task in local_unresolved_tasks(
            self.tasks, affected, after, self.placement)]

    def test_unchanged_unrelated_late_task_does_not_fail_repair(self):
        self.assertEqual(self.check({'repair'}, {'repair': (3, '2026-11-24', 40)}), [])

    def test_affected_late_task_must_be_repaired(self):
        self.assertEqual(self.check({'old-late'}, {}), ['old-late'])

    def test_new_lateness_or_missing_assignment_is_rejected(self):
        for final in ((3, '2026-11-26', 40), (None, None, None), (3, None, 40)):
            with self.subTest(final=final):
                self.assertEqual(self.check({'repair'}, {'repair': final}), ['repair'])

    def test_frozen_task_movement_is_rejected_even_when_on_time(self):
        self.assertEqual(self.check({'repair'}, {'old-late': (3, '2026-11-23', 40)}), ['old-late'])

    def test_incomplete_frozen_assignment_is_not_accepted(self):
        self.late['start'] = None
        self.assertEqual(self.check({'repair'}, {}), ['old-late'])

    def test_affected_late_task_can_be_repaired(self):
        self.assertEqual(self.check({'old-late'}, {'old-late': (3, '2026-11-23', 40)}), [])


if __name__ == '__main__':
    unittest.main()
