import math
import re


def _number(value):
    if value is None:
        return 0.0
    if isinstance(value, (list, tuple)):
        if not value or (len(value) == 1 and value[0] is None):
            return 0.0
        if len(value) != 1 or isinstance(value[0], bool):
            return math.nan
        return _number(value[0])
    if isinstance(value, str):
        value = value.strip('\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff')
        if not value:
            return 0.0
        if re.fullmatch(r'0(?:[xX][0-9a-fA-F]+|[bB][01]+|[oO][0-7]+)', value):
            value = int(value, 0)
        elif not re.fullmatch(r'[+-]?(?:Infinity|(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)', value):
            return math.nan
    elif not isinstance(value, (bool, int, float)):
        return math.nan
    try:
        return float(value)
    except OverflowError:
        return -math.inf if value < 0 else math.inf


def solve(value=math.nan):
    """Compute the artifact's piecewise numeric score."""
    number = _number(value)
    truncated = float(math.trunc(number)) if math.isfinite(number) and number else number
    if truncated < -80:
        return 3 * truncated - 7
    if truncated < -35:
        return 4 * abs(truncated + 95) - truncated + 19
    if truncated < 0:
        return (truncated + 75) * (truncated + 75) + 2 * truncated - 14
    if truncated < 40:
        return -5 * truncated + 41
    if truncated < 85:
        return -3 * abs(truncated + 30) + 2 * truncated + 53
    return -(truncated + 10) * (truncated + 10) - 2 * truncated + 80


main = solve
