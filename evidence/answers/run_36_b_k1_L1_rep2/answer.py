def _count(value):
    if isinstance(value, str):
        return value.count("a") + 2 * value.count("b") - value.count("c")
    if value is None:
        return 0
    if isinstance(value, bool):
        return _count("true" if value else "false")
    if isinstance(value, (list, tuple)):
        return sum(_count(item) for item in value)
    if isinstance(value, (int, float)):
        return _count("NaN") if value != value else 0
    return _count("[object Object]")


def solve(raw=""):
    """Return the constant state and weighted count for a JS-like input."""
    return {"state": 0, "count": _count(raw)}
