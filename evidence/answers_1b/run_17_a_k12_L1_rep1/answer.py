import math
import re


_JS_SPACE = '\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff'


def _number(value):
    if value is None:
        return 0.0
    try:
        if isinstance(value, str):
            value = value.strip(_JS_SPACE)
            if not value:
                return 0.0
            if re.fullmatch(r'0(?:[xX][0-9a-fA-F]+|[bB][01]+|[oO][0-7]+)', value):
                return float(int(value, 0))
            if not re.fullmatch(r'[+-]?(?:Infinity|(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)', value):
                return math.nan
        elif not isinstance(value, (int, float)):
            return math.nan
        return float(value)
    except OverflowError:
        return -math.inf if isinstance(value, int) and value < 0 else math.inf


def solve(value=math.nan):
    """Evaluate the artifact's piecewise function for a scalar input."""
    number = _number(value)
    if math.isfinite(number) and number != 0:
        number = math.copysign(math.trunc(number), number)
    if number < -110:
        return 3 * number - 7
    if number < -88:
        return 4 * abs(number + 95) - number + 19
    if number < -66:
        return (number + 75) * (number + 75) + 2 * number - 14
    if number < -44:
        return -5 * number + 41
    if number < -22:
        return -3 * abs(number + 30) + 2 * number + 53
    if number < 0:
        return -(number + 10) * (number + 10) - 2 * number + 80
    if number < 22:
        return 7 * number - 11
    if number < 44:
        return 5 * abs(number - 33) - 2 * number - 29
    if number < 66:
        return (number - 55) * (number - 55) - 3 * number + 62
    if number < 88:
        return -4 * number + 105
    if number < 110:
        return 6 * abs(number - 99) + number - 47
    return (2 * (number - 115)) * (number - 115) - number + 33
