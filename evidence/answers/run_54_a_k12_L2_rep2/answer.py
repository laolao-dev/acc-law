import math
import re


def _number(value):
    if value is None:
        return 0.0
    if isinstance(value, (int, float)):
        try:
            return float(value)
        except OverflowError:
            return -math.inf if value < 0 else math.inf
    if isinstance(value, str):
        text = value.strip(' \t\n\r\v\f\xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff')
        if not text:
            return 0.0
        if re.fullmatch(r'0(?:[xX][0-9a-fA-F]+|[oO][0-7]+|[bB][01]+)', text):
            return _number(int(text, 0))
        if re.fullmatch(r'[+-]?(?:Infinity|(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)', text):
            return float(text)
    return math.nan


def solve(argument=math.nan):
    """Return the artifact's piecewise numeric result for a scalar argument."""
    value = _number(argument)
    if math.isfinite(value):
        value = float(math.trunc(value))

    if value < -110:
        return 3 * value - 7
    if value < -88:
        return 4 * abs(value + 95) - value + 19
    if value < -66:
        return (value + 75) * (value + 75) + 2 * value - 14
    if value < -44:
        return -5 * value + 41
    if value < -22:
        return -3 * abs(value + 30) + 2 * value + 53
    if value < 0:
        return -(value + 10) * (value + 10) - 2 * value + 80
    if value < 22:
        return 7 * value - 11
    if value < 44:
        return 5 * abs(value - 33) - 2 * value - 29
    if value < 66:
        return (value - 55) * (value - 55) - 3 * value + 62
    if value < 88:
        return -4 * value + 105
    if value < 110:
        return 6 * abs(value - 99) + value - 47
    return 2 * (value - 115) * (value - 115) - value + 33
