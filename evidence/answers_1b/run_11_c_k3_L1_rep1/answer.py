import math
import re
from decimal import Decimal


_UNDEFINED = object()


def _js_string(value):
    if value is _UNDEFINED:
        return "undefined"
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return value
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
        decimal = Decimal(repr(number))
        if 1e-6 <= abs(number) < 1e21:
            text = format(decimal, "f")
            return text.rstrip("0").rstrip(".") if "." in text else text
        mantissa, exponent = format(decimal, "e").split("e")
        mantissa = mantissa.rstrip("0").rstrip(".") if "." in mantissa else mantissa
        return f"{mantissa}e{int(exponent):+d}"
    if isinstance(value, (list, tuple)):
        return ",".join("" if item is None else _js_string(item) for item in value)
    return "[object Object]"


def solve(raw=_UNDEFINED):
    """Normalize text using the JavaScript solve function's return-value rules."""
    text = re.sub(r" +", " ", _js_string(raw)).strip(" ")
    text = text.replace("->", ":").replace("<-", "=")
    if text.startswith("[") and text.endswith("]"):
        return "tag:" + text[1:-1]
    return text
