"""Opt-in bridge to the existing supervised worker; no database access.

No configured reserve means no worker launch. The parent retains all validation,
transactions and the existing request gate. Do not activate until calibrated.
"""
import os

from fastapi import HTTPException
from resource_solver_transport import encode_inputs, decode_result, measured_reserve_mib


def reserve_bytes(raw, mib):
    return measured_reserve_mib(raw)*mib


def solve(*, core, run_worker, memory_error, enabled, today, placement, fixed_task,
          eligible, windows, daily_limit, tasks, workers, shifts, days,
          policy='coverage_first', time_limit=None, diagnostics=None,
          local_stability=False, frozen_pending=(), leave_start_floor=None):
    options=dict(local_stability=local_stability,frozen_pending=frozen_pending,
                 leave_start_floor=leave_start_floor)
    if not enabled:
        return core(tasks,workers,shifts,days,policy,time_limit,diagnostics,**options,
                    today=today,placement=placement,fixed_task=fixed_task,
                    eligible=eligible,windows=windows,daily_limit=daily_limit)
    captured=today()
    try:
        measured_reserve_mib(os.getenv('SHELTER_SOLVER_RESERVE_MIB'))
        payload=encode_inputs(tasks,workers,shifts,days,policy,time_limit,diagnostics,
                              today=captured,windows=windows,daily_limit=daily_limit,**options)
        values=run_worker('schedule',payload)
        if not isinstance(values,list) or len(values)!=1 or not isinstance(values[0],dict):
            raise ValueError('Invalid scheduling worker response')
        # Midnight invalidates the private solve context, never auto-retry.
        if today()!=captured:
            raise HTTPException(409,'排程日期已更新，請重新預覽')
        return decode_result(values[0],diagnostics,leave=leave_start_floor is not None)
    except (ValueError,OSError,KeyError,TypeError,memory_error) as exc:
        raise HTTPException(503,'排程運算資源不足或暫時無法完成，請稍後重試',
                            headers={'Retry-After':'5'}) from exc
