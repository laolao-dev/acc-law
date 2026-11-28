"""Python equivalent of the artifact's solve function."""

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


def _input_text(value):
    """Preserve the relevant characters of JavaScript's string conversion."""
    if isinstance(value, str):
        return value
    if value is None or isinstance(value, (int, float)):
        return "a" if value is False else ""
    if isinstance(value, (list, tuple)):
        return ",".join(map(_input_text, value))
    return "[object Object]"


def solve(raw="") -> dict[str, int]:
    """Return the final state and count for a string or ordinary JSON-like input."""
    state, count = 0, 0
    for char in _input_text(raw):
        column = _COLUMNS.get(char)
        if column is not None:
            state, delta = _TRANSITIONS[state][column]
            count += delta
    return {"state": state, "count": count}
