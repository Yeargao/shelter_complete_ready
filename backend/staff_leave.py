"""Date-specific leave, independent of weekly defaults and daily shift overrides."""
import json
from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel, Field


class LeaveInput(BaseModel):
    full_day: bool = False
    intervals: list[tuple[str, str]] = Field(default_factory=list, max_length=96)
    disposition: Literal['pool', 'auto'] | None = None
    expected_preview: str | None = Field(default=None, pattern=r'^[a-f0-9]{64}$')
    expected_revision: str | None = Field(default=None, pattern=r'^[a-f0-9]{64}$')


def migrate(db):
    db.execute('''CREATE TABLE IF NOT EXISTS staff_daily_leave (
        staff_id INTEGER NOT NULL, day TEXT NOT NULL, payload TEXT NOT NULL,
        PRIMARY KEY(staff_id, day))''')
    db.execute('''CREATE TABLE IF NOT EXISTS staff_leave_history (
        id INTEGER PRIMARY KEY, staff_id INTEGER NOT NULL, day TEXT NOT NULL,
        user_id INTEGER NOT NULL, before_payload TEXT NOT NULL, after_payload TEXT NOT NULL,
        changed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)''')


def empty_leave():
    return {'full_day': False, 'intervals': []}


def get_leave(db, staff_id, day):
    record = db.execute('SELECT payload FROM staff_daily_leave WHERE staff_id=? AND day=?', (staff_id, day)).fetchone()
    return json.loads(record[0]) if record else empty_leave()


def leave_by_date(db, first, last):
    return {(row['staff_id'], row['day']): json.loads(row['payload']) for row in db.execute(
        'SELECT * FROM staff_daily_leave WHERE day BETWEEN ? AND ?', (first, last))}


def normalize(body, shift, slot):
    if body.full_day and body.intervals:
        raise HTTPException(422, '全日請假不可同時設定部分時段')
    begin, end = slot(shift['shift_start']), slot(shift['shift_end'])
    intervals = sorted(body.intervals)
    previous = begin
    for left, right in intervals:
        lo, hi = slot(left), slot(right)
        if not begin <= lo < hi <= end or lo < previous:
            raise HTTPException(422, '請假區間須在工作時段內、開始早於結束且不重疊')
        previous = hi
    return {'full_day': body.full_day, 'intervals': [list(pair) for pair in intervals]}


def leave_breaks(shift, slot):
    leave = shift.get('leave') or empty_leave()
    if leave['full_day']:
        return [(slot(shift['shift_start']), slot(shift['shift_end']))]
    return [(slot(lo), slot(hi)) for lo, hi in leave['intervals']]


def overlaps(shift, start, end, slot):
    return any(start < hi and end > lo for lo, hi in leave_breaks(shift, slot))


def write(db, staff_id, day, user_id, value):
    before = get_leave(db, staff_id, day)
    if before == value:
        return False
    old_json, new_json = (json.dumps(x, sort_keys=True, separators=(',', ':')) for x in (before, value))
    db.execute('''INSERT INTO staff_daily_leave VALUES (?,?,?)
        ON CONFLICT(staff_id,day) DO UPDATE SET payload=excluded.payload''', (staff_id, day, new_json))
    db.execute('''INSERT INTO staff_leave_history(staff_id,day,user_id,before_payload,after_payload)
        VALUES (?,?,?,?,?)''', (staff_id, day, user_id, old_json, new_json))
    db.execute('INSERT INTO weekly_events(staff_id,event,shift_day) VALUES (?,?,?)', (staff_id, 'leave', day))
    return True
