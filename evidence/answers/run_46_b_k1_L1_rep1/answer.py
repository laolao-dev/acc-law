def _js_string(value):
    if isinstance(value, str):
        return value
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (list, tuple)):
        return ",".join("" if item is None else _js_string(item) for item in value)
    if isinstance(value, dict):
        return "[object Object]"
    if isinstance(value, float) and value != value:
        return "NaN"
    return str(value)


def solve(value):
    """Return the artifact's result for a string or ordinary JSON-like input."""
    text = _js_string(value)
    return {"state": 0, "count": text.count("a") + 2 * text.count("b") - text.count("c")}
