_TRANSITIONS = (
    {"a": (1, 1), "b": (1, 2), "c": (2, -1)},
    {"a": (2, 2), "b": (0, 0), "c": (0, 2)},
    {"a": (0, 3), "b": (2, 4), "c": (1, 4)},
)


def _string_for_scan(value):
    if isinstance(value, str):
        return value
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (list, tuple)):
        return ",".join(_string_for_scan(item) for item in value)
    if isinstance(value, dict):
        if "toString" in value:
            raise TypeError("Cannot convert object to primitive value")
        return "[object Object]"
    return ""


def solve(value=None):
    """Return the final state and count for a string or JSON-like value."""
    state = count = 0
    for character in _string_for_scan(value):
        state, delta = _TRANSITIONS[state].get(character, (state, 0))
        count += delta
    return {"state": state, "count": count}
