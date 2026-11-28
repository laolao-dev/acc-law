import math
import re


_JS_WHITESPACE = "\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"


def _number(value):
    if value is None:
        return 0.0
    if isinstance(value, str):
        value = value.strip(_JS_WHITESPACE)
        if not value:
            return 0.0
        if re.fullmatch(r"0(?:[xX][0-9a-fA-F]+|[oO][0-7]+|[bB][01]+)", value):
            value = int(value, 0)
        elif not re.fullmatch(r"[+-]?(?:Infinity|(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)", value):
            return math.nan
    if isinstance(value, (int, float, str)):
        try:
            return float(value)
        except OverflowError:
            return -math.inf if value < 0 else math.inf
    return math.nan


def solve(value=math.nan):
    """Return the JavaScript solve result for a scalar input (None maps to null)."""
    number = _number(value)
    truncated = float(math.trunc(number)) if math.isfinite(number) else number
    return 3.0 * truncated - 7.0
