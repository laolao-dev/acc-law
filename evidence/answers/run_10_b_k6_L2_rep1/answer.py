_TRANSITIONS = (
    ((1, 1), (1, 2), (5, -1)),
    ((2, 2), (3, 0), (0, 2)),
    ((3, 3), (5, 4), (1, 4)),
    ((4, 4), (1, -1), (2, -1)),
    ((5, 5), (3, 6), (3, 2)),
    ((0, 6), (5, -2), (4, 4)),
)
_SYMBOL_INDEX = {"a": 0, "b": 1, "c": 2}


def _relevant_text(value):
    if isinstance(value, str):
        return value
    if value is False:
        return "false"
    if isinstance(value, (list, tuple)):
        return ",".join(_relevant_text(item) for item in value)
    if isinstance(value, dict):
        if "toString" in value:
            raise TypeError("Cannot convert object to primitive value")
        return "[object Object]"
    return ""


def solve(value=None):
    """Return the final state and count for a string or ordinary JSON value."""
    state, count = 0, 0
    for symbol in _relevant_text(value):
        index = _SYMBOL_INDEX.get(symbol)
        if index is not None:
            state, delta = _TRANSITIONS[state][index]
            count += delta
    return {"state": state, "count": count}
