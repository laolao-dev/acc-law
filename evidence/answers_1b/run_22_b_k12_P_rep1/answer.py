def _event_text(events):
    if isinstance(events, str):
        return events
    if events is None:
        return "null"
    if isinstance(events, bool):
        return "true" if events else "false"
    if isinstance(events, (list, tuple)):
        return ",".join("" if item is None else _event_text(item) for item in events)
    if isinstance(events, (int, float)):
        return "NaN" if events != events else ""
    return "[object Object]"


def solve(events):
    """Return the final state and accumulated count for an event string."""
    state = count = 0
    for event in _event_text(events):
        if event == "a":
            count += state + 1
            state = (state + 1) % 12
        elif event == "b":
            count += state + 2 if state % 2 == 0 else -(state // 2)
            state = (2 * state + 1) % 12
        elif event == "c":
            count += (-1, 2, 4)[state % 3]
            state = (state - 1) % 12
    return {"state": state, "count": count}
