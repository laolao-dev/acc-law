_TRANSITIONS = (
    ((1, 1), (1, 2), (5, -1)),
    ((2, 2), (3, 0), (0, 2)),
    ((3, 3), (5, 4), (1, 4)),
    ((4, 4), (1, -1), (2, -1)),
    ((5, 5), (3, 6), (3, 2)),
    ((0, 6), (5, -2), (4, 4)),
)
_COLUMNS = {"a": 0, "b": 1, "c": 2}


def _input_text(value):
    if isinstance(value, str):
        return value
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return ""
    if isinstance(value, (list, tuple)):
        return ",".join("" if item is None else _input_text(item) for item in value)
    if isinstance(value, dict):
        return "[object Object]"
    return str(value)


def solve(value=""):
    """Return the final state and signed count after scanning the input."""
    state = count = 0
    for character in _input_text(value):
        column = _COLUMNS.get(character)
        if column is not None:
            state, delta = _TRANSITIONS[state][column]
            count += delta
    return {"state": state, "count": count}
