import math
import re


_UNDEFINED = object()
_JS_WHITESPACE = "\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"
_DECIMAL = r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?"


def _number(value):
    if value is None:
        return 0.0
    if isinstance(value, (int, float)):
        try:
            return float(value)
        except OverflowError:
            return -math.inf if value < 0 else math.inf
    if isinstance(value, str):
        text = value.strip(_JS_WHITESPACE)
        if not text:
            return 0.0
        if text in ("Infinity", "+Infinity", "-Infinity") or re.fullmatch(_DECIMAL, text):
            return float(text)
        if re.fullmatch(r"0(?:[xX][0-9a-fA-F]+|[oO][0-7]+|[bB][01]+)", text):
            return _number(int(text, 0))
    return math.nan


def solve(value=_UNDEFINED):
    """Return the JavaScript solve result for a scalar input (None is null)."""
    number = math.modf(_number(value))[1]
    if number < -25:
        return 3 * number - 7
    if number < 30:
        return 4 * abs(number + 95) - number + 19
    return (number + 75) * (number + 75) + 2 * number - 14
