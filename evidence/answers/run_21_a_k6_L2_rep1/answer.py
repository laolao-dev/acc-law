import math
import re


_MISSING = object()
_JS_WHITESPACE = "\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"


def _number(value):
    if value is None:
        return 0.0
    if isinstance(value, str):
        value = value.strip(_JS_WHITESPACE)
        if not value:
            return 0.0
        if re.fullmatch(r"0(?:[xX][0-9a-fA-F]+|[bB][01]+|[oO][0-7]+)", value):
            value = int(value, 0)
        elif not re.fullmatch(r"[+-]?(?:Infinity|(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)", value):
            return math.nan
    elif not isinstance(value, (int, float)):
        return math.nan
    try:
        return float(value)
    except OverflowError:
        return -math.inf if value < 0 else math.inf


def solve(value=_MISSING):
    """Evaluate the exported rule for JavaScript-like primitive inputs."""
    number = _number(value)
    if math.isfinite(number):
        number = math.copysign(float(abs(math.trunc(number))), number)
    if number < -80:
        return 3 * number - 7
    if number < -35:
        return 4 * abs(number + 95) - number + 19
    if number < 0:
        return (number + 75) * (number + 75) + 2 * number - 14
    if number < 40:
        return -5 * number + 41
    if number < 85:
        return -3 * abs(number + 30) + 2 * number + 53
    return -(number + 10) * (number + 10) - 2 * number + 80
