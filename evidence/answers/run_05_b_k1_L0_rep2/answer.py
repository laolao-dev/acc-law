def _event_string(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, list):
        return ",".join("" if item is None else _event_string(item) for item in value)
    if isinstance(value, dict):
        if "toString" in value:
            raise TypeError("Cannot convert object to primitive value")
        return "[object Object]"
    if isinstance(value, (int, float)):
        return ""
    return str(value)


def solve(events=""):
    """Return the fixed state and weighted count for a string or JSON-like input."""
    text = _event_string(events)
    return {"state": 0, "count": text.count("a") + 2 * text.count("b") - text.count("c")}
