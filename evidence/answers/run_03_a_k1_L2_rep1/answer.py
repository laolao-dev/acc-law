import math
import re


_UNDEFINED = object()
_JS_WHITESPACE = (
    "\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005"
    "\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"
)
_DECIMAL = re.compile(
    r"[+-]?(?:Infinity|(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)"
)


def solve(value=_UNDEFINED):
    """Return the JavaScript solve result for numbers, strings, booleans, or null."""
    if value is None:
        value = 0
    if isinstance(value, str):
        value = value.strip(_JS_WHITESPACE)
        if not value:
            value = 0
        elif re.fullmatch(r"0(?:[xX][0-9a-fA-F]+|[oO][0-7]+|[bB][01]+)", value):
            value = int(value, 0)
        elif not _DECIMAL.fullmatch(value):
            return math.nan
    try:
        number = float(value)
    except TypeError:
        return math.nan
    except OverflowError:
        return -math.inf if value < 0 else math.inf
    if not math.isfinite(number):
        return number
    return 3.0 * float(math.trunc(number)) - 7.0
