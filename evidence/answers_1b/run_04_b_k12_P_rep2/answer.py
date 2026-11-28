_TRANSITIONS = (
    ((1, 1), (1, 2), (11, -1)),
    ((2, 2), (3, 0), (0, 2)),
    ((3, 3), (5, 4), (1, 4)),
    ((4, 4), (7, -1), (2, -1)),
    ((5, 5), (9, 6), (3, 2)),
    ((6, 6), (11, -2), (4, 4)),
    ((7, 7), (1, 8), (5, -1)),
    ((8, 8), (3, -3), (6, 2)),
    ((9, 9), (5, 10), (7, 4)),
    ((10, 10), (7, -4), (8, -1)),
    ((11, 11), (9, 12), (9, 2)),
    ((0, 12), (11, -5), (10, 4)),
)
_COLUMNS = {"a": 0, "b": 1, "c": 2}


def _event_text(value):
    if isinstance(value, str):
        return value
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None or isinstance(value, (int, float)):
        return ""
    if isinstance(value, (list, tuple)):
        return ",".join(_event_text(item) for item in value)
    if isinstance(value, dict):
        if "toString" in value:
            raise TypeError("Cannot convert object to primitive value")
        return "[object Object]"
    raise TypeError("Expected a string or a JSON-like value")


def solve(events):
    """Return the final state and count for a string or JSON-like value."""
    state = count = 0
    for char in _event_text(events):
        column = _COLUMNS.get(char)
        if column is not None:
            state, delta = _TRANSITIONS[state][column]
            count += delta
    return {"state": state, "count": count}
