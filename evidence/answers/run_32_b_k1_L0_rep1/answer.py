def _js_string(value):
    if isinstance(value, str):
        return value
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (list, tuple)):
        return ",".join("" if item is None else _js_string(item) for item in value)
    if isinstance(value, (int, float)):
        return "NaN" if value != value else "0"
    return "[object Object]"


def solve(events):
    """Return the initial state and the weighted count in the input text."""
    text = _js_string(events)
    return {"state": 0, "count": text.count("a") + 2 * text.count("b") - text.count("c")}
