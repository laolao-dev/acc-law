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
_SYMBOLS = {"a": 0, "b": 1, "c": 2}


def _symbols(value):
    """Yield only the relevant characters of the JS string for plain inputs."""
    if isinstance(value, str):
        yield from (character for character in value if character in _SYMBOLS)
    elif value is False:
        yield "a"
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from _symbols(item)
    elif isinstance(value, dict):
        yield from "bcbc"


def solve(raw=""):
    """Return the final state and accumulated count for the input."""
    state = count = 0
    for character in _symbols(raw):
        state, delta = _TRANSITIONS[state][_SYMBOLS[character]]
        count += delta
    return {"state": state, "count": count}
