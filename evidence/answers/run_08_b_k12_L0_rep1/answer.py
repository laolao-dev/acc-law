_TRANSITIONS = (
    {'a': (1, 1), 'b': (1, 2), 'c': (11, -1)},
    {'a': (2, 2), 'b': (3, 0), 'c': (0, 2)},
    {'a': (3, 3), 'b': (5, 4), 'c': (1, 4)},
    {'a': (4, 4), 'b': (7, -1), 'c': (2, -1)},
    {'a': (5, 5), 'b': (9, 6), 'c': (3, 2)},
    {'a': (6, 6), 'b': (11, -2), 'c': (4, 4)},
    {'a': (7, 7), 'b': (1, 8), 'c': (5, -1)},
    {'a': (8, 8), 'b': (3, -3), 'c': (6, 2)},
    {'a': (9, 9), 'b': (5, 10), 'c': (7, 4)},
    {'a': (10, 10), 'b': (7, -4), 'c': (8, -1)},
    {'a': (11, 11), 'b': (9, 12), 'c': (9, 2)},
    {'a': (0, 12), 'b': (11, -5), 'c': (10, 4)},
)


def _event_text(value):
    if value is None:
        return 'null'
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, (list, tuple)):
        return ','.join('' if item is None else _event_text(item) for item in value)
    if isinstance(value, dict):
        if 'toString' in value:
            raise TypeError('Cannot convert object to primitive value')
        return '[object Object]'
    if isinstance(value, float) and value != value:
        return 'NaN'
    return str(value)


def solve(events=''):
    """Return the final state and accumulated score for the event input."""
    state = count = 0
    for event in _event_text(events):
        state, delta = _TRANSITIONS[state].get(event, (state, 0))
        count += delta
    return {'state': state, 'count': count}
