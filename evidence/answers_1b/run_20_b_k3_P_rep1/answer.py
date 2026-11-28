_TRANSITIONS = (
    {"a": (1, 1), "b": (1, 2), "c": (2, -1)},
    {"a": (2, 2), "b": (0, 0), "c": (0, 2)},
    {"a": (0, 3), "b": (2, 4), "c": (1, 4)},
)


def _event_text(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (list, tuple)):
        return ",".join("" if item is None else _event_text(item) for item in value)
    if isinstance(value, dict):
        return "[object Object]"
    return str(value)


def solve(events=""):
    state = count = 0
    for event in _event_text(events):
        state, delta = _TRANSITIONS[state].get(event, (state, 0))
        count += delta
    return {"state": state, "count": count}
