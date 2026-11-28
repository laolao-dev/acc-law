from decimal import Decimal
from math import isinf, isnan


_UNDEFINED = object()


def _js_string(value):
    if value is _UNDEFINED:
        return "undefined"
    if value is None:
        return "null"
    if isinstance(value, str):
        return value
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        try:
            number = float(value)
        except OverflowError:
            return "-Infinity" if value < 0 else "Infinity"
        if isnan(number):
            return "NaN"
        if isinf(number):
            return "-Infinity" if number < 0 else "Infinity"
        if not number:
            return "0"
        decimal = Decimal(repr(number)).normalize()
        if 1e-6 <= abs(number) < 1e21:
            return format(decimal, "f")
        mantissa, exponent = format(decimal, "e").split("e")
        return f"{mantissa}e{int(exponent):+d}"
    if isinstance(value, (list, tuple)):
        return ",".join("" if item is None else _js_string(item) for item in value)
    return "[object Object]"


def solve(value=_UNDEFINED):
    """Normalize text as the JavaScript export does, with ordinary JS value coercion."""
    text = " ".join(part for part in _js_string(value).split(" ") if part)
    text = text.replace("->", ":").replace("<-", "=")
    if text.startswith("[") and text.endswith("]"):
        return "tag:" + text[1:-1]
    return text
