"""Request-local semantic usage, shared by Agent and read-only chat."""
from contextvars import ContextVar
from functools import wraps
from time import perf_counter
import hashlib
import json
import logging
import re
import sqlite3
from inspect import signature

_current = ContextVar('chat_semantic_usage', default=None)


def observation(error, *, attempt=None):
    trace = _current.get()
    if trace is None:
        return
    if error and error not in trace['fallback_reasons']:
        trace['fallback_reasons'].append(error)
    if attempt is not None:
        trace['attempts'].append(attempt)



# Only server-produced enum metadata is copied into this response trace.
# Never copy prompts, model text, evidence references, task/animal IDs or tokens.
_STAGES = {'read_response', 'guidance', 'suggested', 'draft_prepared',
           'submitted', 'cancelled_or_noop'}
_INTENT_SOURCES = {'local', 'local_multi', 'gemini_function', 'gemini', 'rules'}
_COMMAND_TYPES = {'clarify', 'staff_report', 'animal_action', 'link'}


def receipt_ref(value):
    # Only high-entropy server-issued draft identifiers, never user text.
    return hashlib.sha256(value.encode()).hexdigest() if isinstance(value,str) and re.fullmatch(r'[a-f0-9]{32}',value) else None


def decision_endpoint(function_name, id_parameter, *, success_status=None):
    """Receipt for the actual returned transaction result, after handler exit."""
    def decorate(handler):
        @wraps(handler)
        def call(*args, **kwargs):
            from fastapi import HTTPException
            from uuid import uuid4
            trace={'trace_id':uuid4().hex,'function':function_name,'transaction_result':'unknown'}
            try:
                result=handler(*args,**kwargs)
            except HTTPException as exc:
                # No correlation reference for rejected/unauthorized requests.
                trace.update(outcome='rejected',http_status=exc.status_code)
                # Only copy a closed set of rules emitted by the actual
                # function's validator. Never expose arbitrary headers or a draft reference.
                rule=(exc.headers or {}).get('X-Rule-ID')
                allowed_rules={
                    'report_care_task':('REPORT.DOSE_DATE_LABEL','REPORT.DOSE_DATE_FUTURE'),
                    'correct_animal_record':('ADMIN.CORRECTION.FIELD_SET','ADMIN.CORRECTION.FIELD_VALUE',
                        'ADMIN.CORRECTION.DEWORM_DATE_SCOPE','ADMIN.CORRECTION.VACCINE_DATE_FUTURE'),
                }
                if exc.status_code==422 and rule in allowed_rules.get(function_name,()):
                    trace['rule_ids']=[rule]
                exc.headers={**(exc.headers or {}),'X-Decision-Trace':json.dumps(trace,separators=(',',':'))}
                raise
            except sqlite3.Error as exc:
                # An escaping database error alone cannot prove rollback,
                # including an ambiguous commit. No raw SQL or object receipt.
                trace.update(outcome='error',http_status=500)
                logging.getLogger(__name__).error(
                    'Decision endpoint database error: trace_id=%s function=%s error_type=%s',
                    trace['trace_id'],function_name,type(exc).__name__)
                raise HTTPException(500,'資料庫操作失敗，請重新核對狀態',
                    headers={'X-Decision-Trace':json.dumps(trace,separators=(',',':'))}) from exc
            identifier=signature(handler).bind(*args,**kwargs).arguments.get(id_parameter)
            status=result.get('status')
            if success_status is not None and result.get('ok') is True:
                status=success_status
            outcome=('idempotent_replay' if result.get('duplicate') else 'applied') if status=='applied' else 'cancelled' if status=='cancelled' else 'unknown'
            if status=='no_op':
                outcome='no_op'
            trace.update(outcome=outcome,receipt_ref=receipt_ref(identifier) if outcome!='no_op' else None,
                         transaction_result='committed' if outcome=='applied' else 'no_new_business_write' if outcome in ('idempotent_replay','cancelled','no_op') else 'unknown')
            return {**result,'decision_trace':trace}
        return call
    return decorate


def decision_trace(result):
    """Summarize observable handler results, not hidden model reasoning.

    This is a request-local candidate/handler receipt. Confirmation receipts
    are separate and correlated only by a non-authorizing opaque reference.
    """
    from uuid import uuid4
    from chat_semantic import FUNCTIONS
    from chat_intent import OPERATION_INTENTS

    trace_id = uuid4().hex
    steps = []
    turns = result.get('turns')
    if not isinstance(turns, list):
        turns = [{'intent': result.get('operation_intent'), 'answer': result}]
    for index, turn in enumerate(turns, 1):
        answer = turn.get('answer') or {}
        command = turn.get('command') or {}
        name = turn.get('function')
        spec = FUNCTIONS.get(name) if isinstance(name, str) else None
        stage = turn.get('function_stage')
        if not spec or stage not in _STAGES:
            stage = 'unknown'
        source = answer.get('source')
        intent_source = answer.get('intent_source')
        command_type = command.get('type')
        intent = turn.get('intent')
        outcome = 'unknown'
        if stage == 'draft_prepared':
            outcome = 'draft_only'
        elif stage == 'suggested':
            outcome = 'suggestion_only'
        elif stage == 'submitted':
            outcome = 'amendment_request_submitted'
        elif stage == 'cancelled_or_noop':
            outcome = 'cancelled_or_noop'
        elif stage == 'guidance':
            outcome = 'guidance_only'
        elif stage == 'read_response' and spec and not spec.writes:
            outcome = 'read_response'
        elif command_type == 'clarify':
            outcome = 'clarification_or_rejection'
        elif source == 'rules':
            outcome = 'rules_response'
        transaction_result='unknown'
        extension_status=None
        if spec and spec.name=='query_shelter_knowledge' and stage=='read_response':
            receipt=turn.get('knowledge_receipt') or {}
            if receipt.get('status') in ('found','not_found','denied'):
                extension_status=receipt['status']
                transaction_result='no_business_write'
        elif spec and spec.name=='preview_dynamic_schedule' and stage in ('draft_prepared','cancelled_or_noop'):
            plan=(turn.get('schedule_preview') or {}).get('plan',{})
            scope=plan.get('rescheduling',{}).get('scope')
            if scope in ('local','global','global_fallback'):
                extension_status=scope
                if stage=='draft_prepared' and plan.get('plan_id'):
                    transaction_result='plan_metadata_only'
                elif stage=='cancelled_or_noop' and not plan.get('plan_id') and plan.get('solver_status') in ('NO_CHANGE','UNKNOWN'):
                    transaction_result='no_business_write'
        plan_step_status=turn.get('plan_step_status')
        if plan_step_status=='verified_read' and spec and not spec.writes and stage=='read_response':
            transaction_result='no_business_write'
        elif plan_step_status=='awaiting_confirmation' and spec and spec.confirmation and stage=='draft_prepared':
            transaction_result='draft_metadata_only'
        reference=receipt_ref(command.get('draft_id') or command.get('action_id')) if stage=='draft_prepared' else None
        if spec and spec.name=='preview_dynamic_schedule' and stage=='draft_prepared':
            reference=receipt_ref((turn.get('schedule_preview') or {}).get('plan',{}).get('plan_id'))
        clarification=turn.get('clarification') or {}
        # Only a closed vocabulary of decision metadata belongs in telemetry.
        # Neither the user text nor candidate IDs, names or date values are emitted.
        clarification_codes={'SCHEDULE_OPTIONS_REQUIRED':('schedule_options','schedule_parser'),
                             'TASK_AMBIGUOUS':('task','authorized_candidates'),
                             'TASK_UNRESOLVED':('task','authorized_candidates'),
                             'OUTCOME_UNCERTAIN':('result','explicit_uncertainty'),
                             'OUTCOME_REQUIRED':('result','legal_outcomes'),
                             'DOSE_DATE_REQUIRED':('administered_date','verified_record_missing')}
        code=clarification.get('code')
        safe_clarification=None
        if isinstance(code,str) and code in clarification_codes and clarification_codes[code]==(clarification.get('slot'),clarification.get('source')):
            safe_clarification={k:clarification[k] for k in ('code','slot','source')}
            count=clarification.get('candidate_count')
            if type(count) is int and count>=0:
                safe_clarification['candidate_count']=count
            if outcome=='unknown':outcome='clarification_or_rejection'
        parents=turn.get('plan_dependency_steps')
        safe_parents=None
        if (plan_step_status in ('verified_read','read_not_verified','blocked_dependency','awaiting_confirmation')
                and isinstance(parents,list) and len(parents)<=5
                and all(type(parent) is int and 1<=parent<index for parent in parents)
                and len(parents)==len(set(parents))):
            safe_parents=list(parents)
        # Failure evidence is local to the observed plan and uses only step
        # ordinals. Never claim a skipped handler or rule from arbitrary text.
        failure_reason=None
        failed_dependencies=None
        rule_ids=None
        reason=turn.get('plan_failure_reason')
        if plan_step_status=='read_not_verified' and reason=='read_output_not_verified' and safe_parents is not None and stage=='unknown':
            failure_reason=reason
            rule_ids=['TYPED_PLAN_VERIFIED_READ']
        elif plan_step_status=='blocked_dependency' and safe_parents is not None and stage=='unknown':
            failed=turn.get('failed_dependency_steps')
            unverified=[i for i,prior in enumerate(steps,1) if prior['plan_step_status']!='verified_read']
            declared=[parent for parent in safe_parents if parent in unverified]
            expected=(declared if reason=='declared_parent_not_verified' else
                      unverified if reason=='prior_read_not_verified' and not declared else None)
            if (expected and isinstance(failed,list) and all(type(i) is int for i in failed)
                    and failed==expected):
                failure_reason=reason
                failed_dependencies=list(failed)
                rule_ids=['TYPED_PLAN_DECLARED_PARENT' if declared else 'TYPED_PLAN_ALL_PRIOR_READS']
                transaction_result='no_business_write'
        steps.append({
            'step_id': f'{trace_id}:{index}',
            'intent': intent if intent in OPERATION_INTENTS else 'unknown',
            'function': spec.name if spec and stage != 'unknown' else None,
            'function_stage': stage,
            'intent_source': intent_source if intent_source in _INTENT_SOURCES else 'unknown',
            'response_source': source if source in ('db', 'rules', 'gemini') else 'unknown',
            'command_type': command_type if command_type in _COMMAND_TYPES else None,
            'confirmation_required': spec.confirmation if spec and stage != 'unknown' else None,
            'outcome': outcome,
            'receipt_ref':reference,
            # Actual transaction/rule identifiers are not supplied by every branch.
            # Unknown must not be treated as a successful validation or commit.
            'transaction_result': transaction_result,
            'extension_status':extension_status,
            'clarification':safe_clarification,
            'rule_ids': rule_ids,
            'depends_on_steps':safe_parents,
            'plan_failure_reason':failure_reason,
            'failed_dependency_steps':failed_dependencies,
            'plan_step_status':turn.get('plan_step_status') if turn.get('plan_step_status') in
                ('verified_read','read_not_verified','blocked_dependency','awaiting_confirmation') else None,
        })
    return {'schema_version': 1, 'trace_id': trace_id,
            'session_version': result.get('session_version'), 'steps': steps}

def measured(handler):
    @wraps(handler)
    def call(*args, **kwargs):
        if _current.get() is not None:
            return handler(*args, **kwargs)
        import chat_intent
        trace = {'mode': chat_intent.agent_mode(), 'attempts': [], 'fallback_reasons': []}
        token = _current.set(trace)
        start = perf_counter()
        try:
            result = handler(*args, **kwargs)
            trace['latency_ms'] = round((perf_counter() - start) * 1000, 2)
            trace['model_calls'] = len(trace['attempts'])
            for key in ('input_tokens', 'output_tokens', 'total_tokens'):
                values = [attempt[key] for attempt in trace['attempts']]
                trace[key] = sum(values) if all(value is not None for value in values) else None
            return {**result, 'semantic_usage': trace, 'decision_trace': decision_trace(result)}
        finally:
            _current.reset(token)
    return call
