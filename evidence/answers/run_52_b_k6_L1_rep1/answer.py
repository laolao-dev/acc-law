_TRANSITIONS = (
    {"a": (1, 1), "b": (1, 2), "c": (5, -1)},
    {"a": (2, 2), "b": (3, 0), "c": (0, 2)},
    {"a": (3, 3), "b": (5, 4), "c": (1, 4)},
    {"a": (4, 4), "b": (1, -1), "c": (2, -1)},
    {"a": (5, 5), "b": (3, 6), "c": (3, 2)},
    {"a": (0, 6), "b": (5, -2), "c": (4, 4)},
)


def _input_text(value):
    """Represent JavaScript String coercion up to ignored characters."""
    if isinstance(value, str):
        return value
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (list, tuple)):
        return ",".join("" if item is None else _input_text(item) for item in value)
    if isinstance(value, dict):
        if "toString" in value:
            raise TypeError("Cannot convert object to primitive value")
        return "[object Object]"
    if isinstance(value, (int, float)):
        return ""
    raise TypeError("Expected a string or a JSON-like value")


def solve(raw=""):
    """Return the final state and accumulated count for the input."""
    state = count = 0
    for char in _input_text(raw):
        state, delta = _TRANSITIONS[state].get(char, (state, 0))
        count += delta
    return {"state": state, "count": count}
