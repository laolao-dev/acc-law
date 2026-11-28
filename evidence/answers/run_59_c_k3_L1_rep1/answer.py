import math
import re
from decimal import Decimal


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
        if math.isnan(number):
            return "NaN"
        if math.isinf(number):
            return "-Infinity" if number < 0 else "Infinity"
        if number == 0:
            return "0"
        mantissa, separator, exponent = repr(number).partition("e")
        if 1e-6 <= abs(number) < 1e21:
            fixed = format(Decimal(repr(number)), "f")
            return fixed.rstrip("0").rstrip(".") if "." in fixed else fixed
        return f"{mantissa.removesuffix('.0')}e{int(exponent):+d}" if separator else mantissa
    if isinstance(value, (list, tuple)):
        return ",".join("" if item is None else _js_string(item) for item in value)
    if isinstance(value, dict) and "toString" not in value:
        return "[object Object]"
    raise TypeError("Cannot convert value to a JavaScript string")


def solve(value=_UNDEFINED):
    """Normalize text like the JavaScript solver, accepting strings and JSON-like values."""
    text = re.sub(r" +", " ", _js_string(value)).strip(" ")
    text = text.replace("->", ":").replace("<-", "=")
    if text.startswith("[") and text.endswith("]"):
        return "tag:" + text[1:-1]
    return text
