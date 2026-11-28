_COLUMNS = {"a": 0, "b": 1, "c": 2}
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


def _significant_text(value):
    if isinstance(value, str):
        return value
    if value is False:
        return "false"
    if value is True or value is None or isinstance(value, (int, float)):
        return ""
    if isinstance(value, (list, tuple)):
        return ",".join(_significant_text(item) for item in value)
    if isinstance(value, dict):
        if "toString" in value:
            raise TypeError("object cannot be converted to a string")
        return "[object Object]"
    raise TypeError("expected a string or a JSON-like value")


def solve(value=""):
    """Return the final state and accumulated count for the input."""
    state = count = 0
    for character in _significant_text(value):
        column = _COLUMNS.get(character)
        if column is not None:
            state, delta = _TRANSITIONS[state][column]
            count += delta
    return {"state": state, "count": count}
