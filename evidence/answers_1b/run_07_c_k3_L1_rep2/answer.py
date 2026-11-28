import re
from decimal import Decimal


def _js_string(value):
    if isinstance(value, str):
        return value
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        try:
            number = float(value)
        except OverflowError:
            return "-Infinity" if value < 0 else "Infinity"
        if number != number:
            return "NaN"
        if abs(number) == float("inf"):
            return "-Infinity" if number < 0 else "Infinity"
        if number == 0:
            return "0"
        text = repr(number)
        if 1e-6 <= abs(number) < 1e21:
            fixed = format(Decimal(text), "f")
            return fixed.rstrip("0").rstrip(".") if "." in fixed else fixed
        mantissa, exponent = text.split("e")
        return f"{mantissa}e{int(exponent):+d}"
    if isinstance(value, (list, tuple)):
        return ",".join("" if item is None else _js_string(item) for item in value)
    return "[object Object]"


def solve(value):
    """Normalize text as the JavaScript solver does for strings and JSON-like values."""
    text = re.sub(r" +", " ", _js_string(value)).strip(" ")
    text = text.replace("->", ":").replace("<-", "=")
    if text.startswith("[") and text.endswith("]"):
        return "tag:" + text[1:-1]
    return text
