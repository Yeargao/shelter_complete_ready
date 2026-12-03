"""Read-only duration evidence inventory for an authorized offline snapshot.

SQL state-change observations are not continuous active labor measurements.
Never feed these observations into CP-SAT as measured task durations.
"""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from care_workflow import RULES

REQUIRED_COLUMNS={
    'weekly_task_instances':{'instance_id','task_id','animal_id','stay_id','provenance','observed_at','ended_at','disposition'},
    'weekly_task_lifecycle_events':{'instance_id','sequence','event_type','observed_at','payload','schema_version'},
    'weekly_recovery_stays':{'stay_id','animal_id','observed_at','closed_at'},
    'weekly_report_instances':{'report_id','task_id','animal_id','staff_id','status','provenance'},
    'weekly_report_task_instances':{'report_id','instance_id'},
    'weekly_recovery_report_stays':{'report_id','stay_id'},
}
TABLES=tuple(REQUIRED_COLUMNS)
INTERRUPTIONS={'TASK_REOPENED','TASK_CANCELLED','TASK_REMOVED_UNVERIFIED',
               'TASK_REPLACED_UNVERIFIED','TASK_STATE_OBSERVED'}


def timestamp(value):
    t=datetime.fromisoformat(value)
    if t.tzinfo is None or t.utcoffset() is None:
        raise ValueError('unknown timestamp zone')
    return t


def classify(instance, events, verified_reports):
    """One mutually exclusive evidence class per immutable task incarnation."""
    label='other_or_unknown'
    created=[e for e in events if e['event_type']=='TASK_CREATED']
    try:
        initial=json.loads(created[0]['payload']) if len(created)==1 else {}
        if isinstance(initial,dict) and initial.get('label') in RULES:
            label=initial['label']
    except (ValueError,TypeError,IndexError):
        initial={}
    def result(status):
        return label,status
    if instance['ended_at'] is not None or instance['disposition']!='live':
        return result('retired_instance')
    if (instance['provenance']!='observed_insert' or not instance['stay_id']
            or instance['stay_animal']!=instance['animal_id']):
        return result('unknown_instance_or_stay')
    if len(created)!=1 or events[0]['event_type']!='TASK_CREATED' or not isinstance(initial,dict):
        return result('missing_creation_evidence')
    known_types=INTERRUPTIONS|{'TASK_CREATED','TASK_STARTED','TASK_COMPLETED','TASK_ASSIGNED','TASK_UNASSIGNED'}
    if any(e['schema_version']!=1 or e['event_type'] not in known_types for e in events):
        return result('unknown_event_schema')
    if any(e['event_type'] in INTERRUPTIONS for e in events):
        return result('interrupted_or_reopened')
    starts=[e for e in events if e['event_type']=='TASK_STARTED']
    ends=[e for e in events if e['event_type']=='TASK_COMPLETED']
    if not ends:
        return result('no_completion_observation')
    if not starts:
        return result('no_start_observation')
    if len(starts)!=1 or len(ends)!=1 or starts[0]['sequence']>=ends[0]['sequence']:
        return result('ambiguous_state_sequence')
    start,end=starts[0],ends[0]
    if any(start['sequence']<e['sequence']<end['sequence']
            and e['event_type'] in ('TASK_ASSIGNED','TASK_UNASSIGNED') for e in events):
        return result('assignment_changed_during_observation')
    try:
        first=json.loads(start['payload'])
        last=json.loads(end['payload'])
        def consistent(row,state):
            return (row['task_id']==instance['task_id'] and row['animal_id']==instance['animal_id']
                    and row['state']==state and row['label']==initial['label'])
        if not (consistent(initial,'pending') and consistent(first['before'],'pending')
                and consistent(first['after'],'in_progress') and consistent(last['before'],'in_progress')
                and consistent(last['after'],'done')):
            return result('contradictory_state_evidence')
        placement=tuple(first['after'][k] for k in ('staff_id','day','start'))
        if (None in placement or any(tuple(row[k] for k in ('staff_id','day','start'))!=placement
                                    for row in (first['before'],last['before'],last['after']))):
            return result('contradictory_state_evidence')
        ordered_times=[timestamp(e['observed_at']) for e in events]
        sequences=[e['sequence'] for e in events]
        if any(a>=b for a,b in zip(sequences,sequences[1:])):
            return result('ambiguous_state_sequence')
        begin,finish=timestamp(start['observed_at']),timestamp(end['observed_at'])
        intake=timestamp(instance['stay_observed_at'])
        observed=timestamp(instance['observed_at'])
        if (not intake<=observed<=ordered_times[0]<=begin<=finish
                or any(a>b for a,b in zip(ordered_times,ordered_times[1:]))
                or (instance['stay_closed_at'] and finish>timestamp(instance['stay_closed_at']))):
            return result('invalid_observation_time')
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,OverflowError):
        return result('invalid_event_evidence')
    if len(verified_reports)!=1 or verified_reports[0]['staff_id']!=placement[0]:
        return result('unverified_completion_report')
    return result('same_tick_observation_only' if finish==begin else 'ordered_observation_only')


def inventory(db):
    present={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    missing=sorted(set(TABLES)-present)
    missing_columns={}
    for table,required in REQUIRED_COLUMNS.items():
        if table in present:
            columns={row[1] for row in db.execute(f'PRAGMA table_info({table})')}
            if absent:=sorted(required-columns):
                missing_columns[table]=absent
    base={'schema_version':1,'write_operations':0,'eligible_real_labor_samples':0,
          'source':'SQL lifecycle observations, not measured active labor',
          'missing_labor_evidence':['verified actual start/end','pause and resume','waiting time','active labor definition'],
          'solver_input_authorized':False}
    if missing or missing_columns:
        return {**base,'status':'schema_unavailable','missing_tables':missing,'missing_columns':missing_columns,
                'instances':None,'counts':{},'by_task_type':{},'missing_labor_fraction':None}
    counts=Counter()
    by_type=defaultdict(Counter)
    instances=db.execute("""SELECT i.*,s.animal_id AS stay_animal,s.observed_at AS stay_observed_at,
        s.closed_at AS stay_closed_at FROM weekly_task_instances i
        LEFT JOIN weekly_recovery_stays s ON s.stay_id=i.stay_id ORDER BY i.instance_id""")
    for instance in instances:
        events=list(db.execute("""SELECT sequence,event_type,observed_at,payload,schema_version
            FROM weekly_task_lifecycle_events WHERE instance_id=? ORDER BY sequence""",(instance['instance_id'],)))
        reports=list(db.execute("""SELECT r.staff_id FROM weekly_report_task_instances b
            JOIN weekly_report_instances r ON r.report_id=b.report_id
            JOIN weekly_recovery_report_stays s ON s.report_id=r.report_id
            WHERE b.instance_id=? AND r.task_id=? AND r.animal_id=? AND s.stay_id=?
              AND r.status='active' AND r.provenance='verified_submission'""",
            (instance['instance_id'],instance['task_id'],instance['animal_id'],instance['stay_id'])))
        label,status=classify(instance,events,reports)
        counts[status]+=1
        by_type[label][status]+=1
    total=sum(counts.values())
    return {**base,'status':'inventory_only','instances':total,
            'counts':dict(sorted(counts.items())),
            'by_task_type':{label:dict(sorted(rows.items())) for label,rows in sorted(by_type.items())},
            'missing_labor_fraction':1.0 if total else None}


def diagnose(path):
    with closing(sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True)) as db:
        db.row_factory=sqlite3.Row
        db.execute('PRAGMA query_only=ON')
        db.execute('BEGIN')
        return inventory(db)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('database',type=Path)
    args=parser.parse_args()
    print(json.dumps(diagnose(args.database),ensure_ascii=False,indent=2))
