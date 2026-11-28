import math
import re


def _number(value):
    if value is None:
        return 0.0
    if isinstance(value, str):
        value = value.strip("\t\n\v\f\r \xa0\u1680\u2000\u2001\u2002\u2003\u2004"
                            "\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029"
                            "\u202f\u205f\u3000\ufeff")
        if not value:
            return 0.0
        if re.fullmatch(r"0(?:[xX][0-9a-fA-F]+|[bB][01]+|[oO][0-7]+)", value):
            value = int(value, 0)
        elif not re.fullmatch(r"[+-]?(?:Infinity|(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)", value):
            return math.nan
    try:
        return float(value)
    except OverflowError:
        return -math.inf if value < 0 else math.inf
    except (TypeError, ValueError):
        return math.nan


def solve(x):
    """Evaluate the JavaScript piecewise function for scalar inputs."""
    number = _number(x)
    n = float(math.trunc(number)) if math.isfinite(number) else number
    if n < -80:
        return 3 * n - 7
    if n < -35:
        return 4 * abs(n + 95) - n + 19
    if n < 0:
        return (n + 75) * (n + 75) + 2 * n - 14
    if n < 40:
        return -5 * n + 41
    if n < 85:
        return -3 * abs(n + 30) + 2 * n + 53
    return -(n + 10) * (n + 10) - 2 * n + 80
