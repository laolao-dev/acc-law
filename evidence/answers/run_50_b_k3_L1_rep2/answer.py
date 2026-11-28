_TRANSITIONS = (
    {"a": (1, 1), "b": (1, 2), "c": (2, -1)},
    {"a": (2, 2), "b": (0, 0), "c": (0, 2)},
    {"a": (0, 3), "b": (2, 4), "c": (1, 4)},
)


def _relevant_text(value):
    if isinstance(value, str):
        return value
    if value is None:
        return ""
    if isinstance(value, bool):
        return "" if value else "a"
    if isinstance(value, (int, float)):
        return "a" if value != value else ""
    if isinstance(value, (list, tuple)):
        return "".join(_relevant_text(item) for item in value)
    return "[object Object]"


def solve(value=""):
    """Return the final state and count for a string or JSON-like input."""
    state, count = 0, 0
    for character in _relevant_text(value):
        state, delta = _TRANSITIONS[state].get(character, (state, 0))
        count += delta
    return {"state": state, "count": count}
