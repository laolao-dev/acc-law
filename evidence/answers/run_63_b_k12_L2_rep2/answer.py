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
_UNDEFINED = object()


def _relevant_characters(value):
    if isinstance(value, str):
        yield from value
    elif isinstance(value, bool):
        if not value:
            yield "a"
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from _relevant_characters(item)
    elif isinstance(value, dict):
        yield from "bcbc"
    elif value is not _UNDEFINED and value is not None and not isinstance(value, (int, float)):
        raise TypeError("expected a string or a JSON-like value")


def solve(value=_UNDEFINED):
    """Return the final state and accumulated count for the input."""
    state = count = 0
    for character in _relevant_characters(value):
        column = _COLUMNS.get(character)
        if column is not None:
            state, delta = _TRANSITIONS[state][column]
            count += delta
    return {"state": state, "count": count}
