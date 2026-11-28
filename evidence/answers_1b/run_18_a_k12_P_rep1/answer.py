import math
import re


def _number(value):
    if value is None:
        return 0.0
    if isinstance(value, str):
        whitespace = ("\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004"
                      "\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff")
        value = value.strip(whitespace)
        if not value:
            return 0.0
        if re.fullmatch(r"0(?:[xX][0-9a-fA-F]+|[oO][0-7]+|[bB][01]+)", value):
            value = int(value, 0)
        elif not re.fullmatch(
            r"[+-]?(?:Infinity|(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)", value
        ):
            return math.nan
    try:
        return float(value)
    except OverflowError:
        return -math.inf if value < 0 else math.inf
    except (TypeError, ValueError):
        return math.nan


def solve(value):
    """Evaluate the piecewise formula for a number or CLI argument string."""
    number = _number(value)
    n = math.modf(number)[1] if math.isfinite(number) else number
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
