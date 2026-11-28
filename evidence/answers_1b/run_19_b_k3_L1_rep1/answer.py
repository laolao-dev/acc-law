_TRANSITIONS = (
    {"a": (1, 1), "b": (1, 2), "c": (2, -1)},
    {"a": (2, 2), "b": (0, 0), "c": (0, 2)},
    {"a": (0, 3), "b": (2, 4), "c": (1, 4)},
)


def _input_text(raw):
    if isinstance(raw, str):
        return raw
    if isinstance(raw, bool):
        return "true" if raw else "false"
    if isinstance(raw, (list, tuple)):
        return ",".join(_input_text(item) for item in raw)
    if isinstance(raw, dict):
        if "toString" in raw:
            raise TypeError("Cannot convert object to primitive value")
        return "[object Object]"
    if raw is None or isinstance(raw, (int, float)):
        return ""
    raise TypeError("Expected a string or a JSON-like value")


def solve(raw=""):
    """Return the final state and count for a string or JSON-like input."""
    state = count = 0
    for char in _input_text(raw):
        transition = _TRANSITIONS[state].get(char)
        if transition is not None:
            state, delta = transition
            count += delta
    return {"state": state, "count": count}
