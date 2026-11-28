_TRANSITIONS = (
    {"a": (1, 1), "b": (1, 2), "c": (2, -1)},
    {"a": (2, 2), "b": (0, 0), "c": (0, 2)},
    {"a": (0, 3), "b": (2, 4), "c": (1, 4)},
)


def _input_text(value):
    if isinstance(value, str):
        return value
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None:
        return "null"
    if isinstance(value, (list, tuple)):
        return ",".join("" if item is None else _input_text(item) for item in value)
    if isinstance(value, dict):
        if "toString" in value:
            raise TypeError("Cannot convert object to primitive value")
        return "[object Object]"
    if isinstance(value, (int, float)):
        return ""
    raise TypeError("Expected a string or a JSON-compatible value")


def solve(value=""):
    """Return the final state and count after scanning the input."""
    state = count = 0
    for character in _input_text(value):
        transition = _TRANSITIONS[state].get(character)
        if transition is not None:
            state, delta = transition
            count += delta
    return {"state": state, "count": count}
