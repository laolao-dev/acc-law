import math
import re


_UNDEFINED = object()
_JS_WHITESPACE = "\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"


def _number(value):
    if value is None:
        return 0.0
    if isinstance(value, str):
        value = value.strip(_JS_WHITESPACE)
        if not value:
            return 0.0
        if re.fullmatch(r"0(?:[xX][0-9a-fA-F]+|[oO][0-7]+|[bB][01]+)", value):
            value = int(value, 0)
        elif not re.fullmatch(r"[+-]?(?:Infinity|(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)", value):
            return math.nan
    elif not isinstance(value, (int, float)):
        return math.nan
    try:
        return float(value)
    except OverflowError:
        return -math.inf if value < 0 else math.inf


def solve(value=_UNDEFINED):
    """Evaluate the exported piecewise function for JavaScript primitive inputs."""
    number = _number(value)
    x = math.copysign(float(math.trunc(number)), number) if math.isfinite(number) else number
    if x < -110:
        return 3 * x - 7
    if x < -88:
        return 4 * abs(x + 95) - x + 19
    if x < -66:
        return (x + 75) * (x + 75) + 2 * x - 14
    if x < -44:
        return -5 * x + 41
    if x < -22:
        return -3 * abs(x + 30) + 2 * x + 53
    if x < 0:
        return -(x + 10) * (x + 10) - 2 * x + 80
    if x < 22:
        return 7 * x - 11
    if x < 44:
        return 5 * abs(x - 33) - 2 * x - 29
    if x < 66:
        return (x - 55) * (x - 55) - 3 * x + 62
    if x < 88:
        return -4 * x + 105
    if x < 110:
        return 6 * abs(x - 99) + x - 47
    return 2 * (x - 115) * (x - 115) - x + 33
