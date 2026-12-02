"""Request-local semantic usage, shared by Agent and read-only chat."""
from contextvars import ContextVar
from functools import wraps
from time import perf_counter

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


def decision_trace(result):
    """Summarize observable handler results, not hidden model reasoning.

    This is a request-local receipt. Confirmation endpoints and failed HTTP
    transactions are deliberately not certified by this response trace.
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
            # Actual transaction/rule identifiers are not supplied by every branch.
            # Unknown must not be treated as a successful validation or commit.
            'transaction_result': 'unknown',
            'rule_ids': None,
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
