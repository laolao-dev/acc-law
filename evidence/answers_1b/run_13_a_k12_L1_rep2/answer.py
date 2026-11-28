import math
import re


def _number(value):
    if value is None:
        return 0.0
    if isinstance(value, str):
        value = value.strip("\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003"
                            "\u2004\u2005\u2006\u2007\u2008\u2009\u200a"
                            "\u2028\u2029\u202f\u205f\u3000\ufeff")
        if not value:
            return 0.0
        if re.fullmatch(r"0(?:[xX][0-9a-fA-F]+|[oO][0-7]+|[bB][01]+)", value):
            value = int(value, 0)
        elif not re.fullmatch(r"[+-]?(?:Infinity|(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)", value):
            return math.nan
    try:
        return float(value)
    except OverflowError:
        return -math.inf if value < 0 else math.inf
    except (TypeError, ValueError):
        return math.nan


def solve(value):
    """Return the artifact's piecewise result for a scalar input."""
    number = _number(value)
    if not math.isfinite(number):
        return -math.inf if number == -math.inf else math.nan
    number = float(math.trunc(number))

    if number < -110:
        return 3 * number - 7
    if number < -88:
        return 4 * abs(number + 95) - number + 19
    if number < -66:
        offset = number + 75
        return offset * offset + 2 * number - 14
    if number < -44:
        return -5 * number + 41
    if number < -22:
        return -3 * abs(number + 30) + 2 * number + 53
    if number < 0:
        offset = number + 10
        return -offset * offset - 2 * number + 80
    if number < 22:
        return 7 * number - 11
    if number < 44:
        return 5 * abs(number - 33) - 2 * number - 29
    if number < 66:
        offset = number - 55
        return offset * offset - 3 * number + 62
    if number < 88:
        return -4 * number + 105
    if number < 110:
        return 6 * abs(number - 99) + number - 47
    offset = number - 115
    return 2 * offset * offset - number + 33
