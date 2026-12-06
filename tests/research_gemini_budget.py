"""Fail-closed research allocation checks and atomic per-provider-attempt accounting."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3

MAX_ATTEMPTS = 3000
MAX_NANODOLLARS = 5_000_000_000
MAX_ATTEMPTS_PER_TURN = 3


class BudgetDenied(ValueError):
    pass


def unsigned(value):
    if type(value) is not int or value < 0:
        raise BudgetDenied('invalid budget value')
    return value


def verify_append_only(previous, current):
    if 'policy' in previous and previous['policy'] != current.get('policy'):
        raise BudgetDenied('zero-paid policy cannot be removed or changed')
    if 'policy' in current and current['policy'] != {
            'real_transport_enabled': False, 'max_additional_paid_nanodollars': 0,
            'max_total_attempts': MAX_ATTEMPTS}:
        raise BudgetDenied('invalid zero-paid policy')
    old_rows = previous['allocations']
    rows = current['allocations']
    if rows[:len(old_rows)] != old_rows:
        raise BudgetDenied('historical allocations cannot be changed or removed')
    old_history = previous['history']
    old_observations = old_history.get('observed_usage', [])
    if current['history'].get('observed_usage', [])[:len(old_observations)] != old_observations:
        raise BudgetDenied('historical usage observations cannot be changed or removed')
    if old_history['reconciled']:
        history = current['history']
        if (not history['reconciled']
                or unsigned(history['attempts']) < unsigned(old_history['attempts'])
                or unsigned(history['estimated_nanodollars']) < unsigned(old_history['estimated_nanodollars'])
                or not set(old_history['sources']) <= set(history['sources'])):
            raise BudgetDenied('historical totals and sources cannot be reset')


def load_allocation(path, run_id, attempt):
    ledger = json.loads(Path(path).read_bytes())
    # The historical allocation schema supports positive-cost mock fixtures only.
    # No real allocation is authorized under the current policy, even if a file
    # is edited to claim transport_enabled=true or a zero-cost allowance.
    if 'policy' in ledger:
        raise BudgetDenied('real Gemini transport not authorized under zero-paid policy')
    history = ledger['history']
    if ledger['schema'] != 1 or history['reconciled'] is not True or not history['sources']:
        raise BudgetDenied('historical Gemini usage is not reconciled')
    attempts = unsigned(history['attempts'])
    cost = unsigned(history['estimated_nanodollars'])
    by_run = {}
    for entry in ledger['allocations']:
        key = (str(unsigned(entry['run_id'])), str(unsigned(entry['run_attempt'])))
        if key in by_run or not entry['model'] or not entry['pricing_source']:
            raise BudgetDenied('duplicate or unpriced allocation')
        by_run[key] = entry
        attempts += unsigned(entry['attempts'])
        cost += unsigned(entry['estimated_nanodollars'])
    if attempts > MAX_ATTEMPTS or cost > MAX_NANODOLLARS:
        raise BudgetDenied('cumulative authorization exceeded')
    entry = by_run.get((str(run_id), str(attempt)))
    if not entry or not entry['attempts'] or not entry['estimated_nanodollars']:
        raise BudgetDenied('no budget allocation for this exact run and attempt')
    return entry


class AttemptLedger:
    def __init__(self, path, allocation):
        self.path = path
        self.allocation = allocation
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS claims (
                turn_id TEXT NOT NULL, slot INTEGER NOT NULL, reserved INTEGER NOT NULL,
                result TEXT, actual_input_tokens INTEGER, actual_output_tokens INTEGER,
                PRIMARY KEY(turn_id, slot))""")
            db.execute("""CREATE TABLE IF NOT EXISTS binding (
                singleton INTEGER PRIMARY KEY CHECK(singleton=1), allocation TEXT NOT NULL)""")
            db.execute("""CREATE TABLE IF NOT EXISTS stop (
                singleton INTEGER PRIMARY KEY CHECK(singleton=1), reason TEXT NOT NULL)""")
            binding = json.dumps(allocation, sort_keys=True)
            db.execute('INSERT OR IGNORE INTO binding VALUES (1,?)', (binding,))
            if db.execute('SELECT allocation FROM binding WHERE singleton=1').fetchone()[0] != binding:
                raise BudgetDenied('attempt ledger belongs to another allocation')

    def reserve(self, turn_id, slot, cost):
        if unsigned(slot) >= MAX_ATTEMPTS_PER_TURN or unsigned(cost) == 0:
            raise BudgetDenied('invalid retry or reservation')
        with closing(sqlite3.connect(self.path, timeout=30)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            if db.execute('SELECT reason FROM stop WHERE singleton=1').fetchone():
                raise BudgetDenied('provider attempts halted')
            duplicate = db.execute('SELECT 1 FROM claims WHERE turn_id=? AND slot=?',
                                   (turn_id, slot)).fetchone()
            if duplicate:
                raise BudgetDenied('attempt already reserved')
            if slot:
                previous = db.execute('SELECT result FROM claims WHERE turn_id=? AND slot=?',
                                      (turn_id, slot - 1)).fetchone()
                if not previous or previous[0] not in ('rate_limited', 'network_error', 'upstream_error'):
                    raise BudgetDenied('previous attempt was not settled as a retryable failure')
            count, reserved = db.execute('SELECT COUNT(*),COALESCE(SUM(reserved),0) FROM claims').fetchone()
            if count >= self.allocation['attempts'] or reserved + cost > self.allocation['estimated_nanodollars']:
                raise BudgetDenied('reserved budget exhausted')
            db.execute('INSERT INTO claims(turn_id,slot,reserved) VALUES (?,?,?)', (turn_id, slot, cost))

    def settle(self, turn_id, slot, result, input_tokens=None, output_tokens=None):
        if not result:
            raise BudgetDenied('missing provider attempt result')
        for value in (input_tokens, output_tokens):
            if value is not None:
                unsigned(value)
        with closing(sqlite3.connect(self.path, timeout=30)) as db, db:
            changed = db.execute("""UPDATE claims SET result=?,actual_input_tokens=?,actual_output_tokens=?
                WHERE turn_id=? AND slot=? AND result IS NULL""",
                (result, input_tokens, output_tokens, turn_id, slot)).rowcount
            if changed != 1:
                raise BudgetDenied('attempt missing or already settled')

    def halt(self, reason):
        with closing(sqlite3.connect(self.path, timeout=30)) as db, db:
            db.execute('INSERT OR IGNORE INTO stop VALUES (1,?)', (reason,))

    def totals(self):
        with closing(sqlite3.connect(self.path)) as db:
            attempts, known, inputs, outputs, reserved = db.execute("""
                SELECT COUNT(*),COUNT(CASE WHEN actual_input_tokens IS NOT NULL
                    AND actual_output_tokens IS NOT NULL THEN 1 END),
                    SUM(actual_input_tokens),SUM(actual_output_tokens),COALESCE(SUM(reserved),0)
                FROM claims
            """).fetchone()
            return {
                'attempts': attempts, 'with_actual_token_usage': known,
                'input_tokens': (inputs or 0) if known == attempts else None,
                'output_tokens': (outputs or 0) if known == attempts else None,
                'reserved_nanodollars': reserved,
            }
