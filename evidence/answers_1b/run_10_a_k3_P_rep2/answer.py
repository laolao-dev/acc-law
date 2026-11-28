import math
import re


def _number(value):
    if value is None:
        return 0.0
    if isinstance(value, str):
        value = value.strip(
            "\t\n\v\f\r \xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005"
            "\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"
        )
        if not value:
            return 0.0
        if re.fullmatch(r"0(?:[xX][0-9a-fA-F]+|[oO][0-7]+|[bB][01]+)", value):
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
    """Port the JavaScript solver for numbers, strings, booleans, and null (None)."""
    number = math.modf(_number(value))[1]
    if number < -25:
        return 3 * number - 7
    if number < 30:
        return 4 * abs(number + 95) - number + 19
    shifted = number + 75
    return shifted * shifted + 2 * number - 14
