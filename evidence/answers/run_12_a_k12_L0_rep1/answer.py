import math
import re


_JS_SPACE = "\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"
_DECIMAL = re.compile(r"[+-]?(?:Infinity|(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)")
_RADIX = re.compile(r"0(?:[xX][0-9a-fA-F]+|[oO][0-7]+|[bB][01]+)")


def _number(value):
    if value is None:
        return 0.0
    if isinstance(value, str):
        value = value.strip(_JS_SPACE)
        if not value:
            return 0.0
        if _RADIX.fullmatch(value):
            value = int(value, 0)
        elif not _DECIMAL.fullmatch(value):
            return math.nan
    try:
        return float(value)
    except OverflowError:
        return -math.inf if value < 0 else math.inf


def solve(x):
    """Evaluate the JavaScript function for numeric, string, bool, or null input."""
    number = _number(x)
    n = math.copysign(float(math.trunc(number)), number) if math.isfinite(number) else number
    if n < -110:
        return 3 * n - 7
    if n < -88:
        return 4 * abs(n + 95) - n + 19
    if n < -66:
        return (n + 75) * (n + 75) + 2 * n - 14
    if n < -44:
        return -5 * n + 41
    if n < -22:
        return -3 * abs(n + 30) + 2 * n + 53
    if n < 0:
        return -(n + 10) * (n + 10) - 2 * n + 80
    if n < 22:
        return 7 * n - 11
    if n < 44:
        return 5 * abs(n - 33) - 2 * n - 29
    if n < 66:
        return (n - 55) * (n - 55) - 3 * n + 62
    if n < 88:
        return -4 * n + 105
    if n < 110:
        return 6 * abs(n - 99) + n - 47
    return 2 * (n - 115) * (n - 115) - n + 33
