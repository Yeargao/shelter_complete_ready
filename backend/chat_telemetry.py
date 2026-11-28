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
            return {**result, 'semantic_usage': trace}
        finally:
            _current.reset(token)
    return call
