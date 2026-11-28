_TRANSITIONS = (
    {"a": (1, 1), "b": (1, 2), "c": (5, -1)},
    {"a": (2, 2), "b": (3, 0), "c": (0, 2)},
    {"a": (3, 3), "b": (5, 4), "c": (1, 4)},
    {"a": (4, 4), "b": (1, -1), "c": (2, -1)},
    {"a": (5, 5), "b": (3, 6), "c": (3, 2)},
    {"a": (0, 6), "b": (5, -2), "c": (4, 4)},
)


def solve(events: str) -> dict[str, int]:
    """Return the final state and count for an event string."""
    state = count = 0
    for char in events:
        state, delta = _TRANSITIONS[state].get(char, (state, 0))
        count += delta
    return {"state": state, "count": count}
