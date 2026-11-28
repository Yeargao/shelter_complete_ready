"""Dialogue transitions shared by chat turns and draft decisions."""
from enum import StrEnum


class Phase(StrEnum):
    IDLE = 'IDLE'
    RESOLVING = 'RESOLVING'
    COLLECTING = 'COLLECTING'
    CONFIRMING = 'CONFIRMING'
    COMPLETED = 'COMPLETED'
    CANCELLED = 'CANCELLED'
    INVALIDATED = 'INVALIDATED'
    EXPIRED = 'EXPIRED'


TURN = {
    Phase.IDLE: {Phase.IDLE, Phase.RESOLVING, Phase.CANCELLED},
    Phase.RESOLVING: {Phase.IDLE, Phase.RESOLVING, Phase.COLLECTING, Phase.CONFIRMING, Phase.CANCELLED},
    Phase.COLLECTING: {Phase.RESOLVING, Phase.COLLECTING, Phase.CONFIRMING, Phase.CANCELLED, Phase.INVALIDATED, Phase.EXPIRED},
    Phase.CONFIRMING: {Phase.RESOLVING, Phase.COLLECTING, Phase.CONFIRMING, Phase.COMPLETED, Phase.CANCELLED, Phase.INVALIDATED, Phase.EXPIRED},
    Phase.COMPLETED: {Phase.IDLE, Phase.RESOLVING, Phase.CANCELLED},
    Phase.CANCELLED: {Phase.IDLE, Phase.RESOLVING, Phase.CANCELLED},
    Phase.INVALIDATED: {Phase.IDLE, Phase.RESOLVING, Phase.CANCELLED},
    Phase.EXPIRED: {Phase.IDLE, Phase.RESOLVING, Phase.CANCELLED},
}
LIVE = {Phase.RESOLVING, Phase.COLLECTING, Phase.CONFIRMING}


def transition(previous, target):
    previous, target = Phase(previous), Phase(target)
    if target not in TURN[previous]:
        raise ValueError(f'Illegal dialogue transition {previous} -> {target}')
    return target


def advance_turn(previous, target, *, reset=None):
    previous, target = Phase(previous), Phase(target)
    if reset:
        if target == Phase.IDLE:
            return Phase(reset)
        previous = Phase(reset)
    if target == Phase.IDLE and previous in {Phase.COLLECTING, Phase.CONFIRMING}:
        return transition(previous, Phase.INVALIDATED)
    if target in {Phase.COLLECTING, Phase.CONFIRMING} and previous not in LIVE:
        previous = transition(previous, Phase.RESOLVING)
    return transition(previous, target)


def draft_decision(previous, status):
    target = {
        'applied': Phase.COMPLETED,
        'expired': Phase.EXPIRED,
        'invalidated': Phase.INVALIDATED,
        'cancelled': Phase.CANCELLED,
    }[status]
    return transition(previous, target)
