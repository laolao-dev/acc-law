import math
import re


def _number(value):
    while isinstance(value, (list, tuple)):
        if not value:
            return 0.0
        if len(value) != 1 or isinstance(value[0], bool):
            return math.nan
        value = value[0]
    if value is None:
        return 0.0
    if isinstance(value, str):
        value = value.strip(
            "\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003"
            "\u2004\u2005\u2006\u2007\u2008\u2009\u200a"
            "\u2028\u2029\u202f\u205f\u3000\ufeff"
        )
        if not value:
            return 0.0
        if re.fullmatch(r"0(?:[xX][0-9a-fA-F]+|[bB][01]+|[oO][0-7]+)", value):
            value = int(value, 0)
        elif not re.fullmatch(
            r"[+-]?(?:Infinity|(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)",
            value,
        ):
            return math.nan
    elif not isinstance(value, (int, float)):
        return math.nan
    try:
        return float(value)
    except OverflowError:
        return -math.inf if value < 0 else math.inf


def solve(value):
    """Compute the artifact's piecewise numeric result."""
    number = _number(value)
    if math.isfinite(number):
        number = math.copysign(float(math.trunc(number)), number)
    if number < -25:
        return 3 * number - 7
    if number < 30:
        return 4 * abs(number + 95) - number + 19
    shifted = number + 75
    return shifted * shifted + 2 * number - 14
