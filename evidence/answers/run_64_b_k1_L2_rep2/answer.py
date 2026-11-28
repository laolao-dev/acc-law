_UNDEFINED = object()


def _scoring_text(value):
    if value is _UNDEFINED:
        return "undefined"
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return value
    if isinstance(value, (list, tuple)):
        return ",".join("" if item is None else _scoring_text(item) for item in value)
    if isinstance(value, dict):
        if "toString" in value:
            raise TypeError("Cannot convert object to primitive value")
        return "[object Object]"
    if isinstance(value, (int, float)):
        return ""
    raise TypeError("Expected a JSON-like value")


def solve(value=_UNDEFINED):
    """Return the weighted count of lowercase a, b, and c for a JSON-like value."""
    text = _scoring_text(value)
    return {"state": 0, "count": text.count("a") + 2 * text.count("b") - text.count("c")}
