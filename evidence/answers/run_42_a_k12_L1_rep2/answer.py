import math
import re


def _number(value):
    if value is None:
        return 0.0
    if isinstance(value, str):
        value = re.sub(r'^[\s\ufeff]+|[\s\ufeff]+$', '', value)
        if not value:
            return 0.0
        for pattern, base in ((r'0[xX][0-9a-fA-F]+', 16), (r'0[bB][01]+', 2),
                              (r'0[oO][0-7]+', 8)):
            if re.fullmatch(pattern, value):
                return _number(int(value, base))
        if not re.fullmatch(r'[+-]?(?:Infinity|(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)', value):
            return math.nan
    try:
        return float(value)
    except OverflowError:
        return -math.inf if value < 0 else math.inf
    except (TypeError, ValueError):
        return math.nan


def solve(value=math.nan):
    """Evaluate the artifact's piecewise function for a scalar input."""
    number = _number(value)
    n = float(math.trunc(number)) if math.isfinite(number) else number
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
