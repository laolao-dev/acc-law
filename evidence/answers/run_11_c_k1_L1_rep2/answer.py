"""Return-value equivalent of the artifact's solve function."""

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
    if isinstance(value, (list, tuple)):
        return ",".join("" if item is None else _js_string(item) for item in value)
    if isinstance(value, (int, float)):
        try:
            number = float(value)
        except OverflowError:
            return "-Infinity" if value < 0 else "Infinity"
        if math.isnan(number):
            return "NaN"
        if math.isinf(number):
            return "-Infinity" if number < 0 else "Infinity"
        if not number:
            return "0"
        if 1e-6 <= abs(number) < 1e21:
            text = format(Decimal(repr(number)), "f")
            return text.rstrip("0").rstrip(".") if "." in text else text
        mantissa, exponent = repr(number).split("e")
        return f"{mantissa.removesuffix('.0')}e{int(exponent):+d}"
    return "[object Object]"


def solve(raw=_UNDEFINED):
    """Coerce a string or JSON-like value, then normalize ASCII spaces."""
    return re.sub(r" +", " ", _js_string(raw)).strip(" ")
