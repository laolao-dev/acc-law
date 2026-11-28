import math
import re


_UNDEFINED = object()
_WHITESPACE = "\t\n\v\f\r \xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"
_DECIMAL = re.compile(r"[+-]?(?:Infinity|(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)")
_RADIX = re.compile(r"0(?:[xX][0-9a-fA-F]+|[oO][0-7]+|[bB][01]+)")


def _number(value):
    if value is None:
        return 0.0
    if isinstance(value, list):
        while isinstance(value, list):
            if not value:
                return 0.0
            if len(value) != 1:
                return math.nan
            value = value[0]
        if isinstance(value, bool):
            return math.nan
        if value is None:
            return 0.0
    if isinstance(value, str):
        value = value.strip(_WHITESPACE)
        if not value:
            return 0.0
        if _RADIX.fullmatch(value):
            value = int(value, 0)
        elif not _DECIMAL.fullmatch(value):
            return math.nan
    if not isinstance(value, (str, int, float)):
        return math.nan
    try:
        return float(value)
    except OverflowError:
        return -math.inf if value < 0 else math.inf


def solve(value=_UNDEFINED):
    """Compute the JavaScript solve result for a number or JSON-like input."""
    number = _number(value)
    if math.isfinite(number) and number != 0:
        number = float(math.trunc(number))
    if number < -25:
        return 3 * number - 7
    if number < 30:
        return 4 * abs(number + 95) - number + 19
    return (number + 75) * (number + 75) + 2 * number - 14
