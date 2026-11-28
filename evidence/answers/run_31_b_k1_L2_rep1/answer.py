def _score(value):
    if isinstance(value, str):
        return value.count("a") + 2 * value.count("b") - value.count("c")
    if value is False:
        return 1
    if value is None or isinstance(value, (bool, int, float)):
        return 0
    if isinstance(value, (list, tuple)):
        return sum(map(_score, value))
    if isinstance(value, dict):
        if "toString" not in value:
            return 2
        raise TypeError("Cannot convert object to primitive value")
    raise TypeError("Expected a string or a JSON-like value")


def solve(value=""):
    """Return the JavaScript solver's result for strings and JSON-like values."""
    return {"state": 0, "count": _score(value)}
