import math
import re


_JS_WHITESPACE = (
    '\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006'
    '\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff'
)
_DECIMAL = re.compile(
    r'[+-]?(?:Infinity|(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)'
)


def _number(value):
    if value is None:
        return 0.0
    try:
        if isinstance(value, str):
            value = value.strip(_JS_WHITESPACE)
            if not value:
                return 0.0
            if re.fullmatch(r'0(?:[xX][0-9a-fA-F]+|[bB][01]+|[oO][0-7]+)', value):
                return float(int(value, 0))
            return float(value) if _DECIMAL.fullmatch(value) else math.nan
        if isinstance(value, (int, float)):
            return float(value)
    except OverflowError:
        return -math.inf if isinstance(value, int) and value < 0 else math.inf
    return math.nan


def solve(value=math.nan):
    """Evaluate the artifact's piecewise formula for a scalar input."""
    number = _number(value)
    n = float(math.trunc(number)) if math.isfinite(number) else number
    if n < -110:
        return 3 * n - 7
    if n < -88:
        return 4 * abs(n + 95) - n + 19
    if n < -66:
        delta = n + 75
        return delta * delta + 2 * n - 14
    if n < -44:
        return -5 * n + 41
    if n < -22:
        return -3 * abs(n + 30) + 2 * n + 53
    if n < 0:
        delta = n + 10
        return -delta * delta - 2 * n + 80
    if n < 22:
        return 7 * n - 11
    if n < 44:
        return 5 * abs(n - 33) - 2 * n - 29
    if n < 66:
        delta = n - 55
        return delta * delta - 3 * n + 62
    if n < 88:
        return -4 * n + 105
    if n < 110:
        return 6 * abs(n - 99) + n - 47
    delta = n - 115
    return (2 * delta) * delta - n + 33
