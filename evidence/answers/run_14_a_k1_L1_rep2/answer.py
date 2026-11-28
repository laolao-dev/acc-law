import math
import re


def _number(value):
    if value is None:
        return 0.0
    if isinstance(value, str):
        value = value.strip(
            "\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004"
            "\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"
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
    try:
        return float(value)
    except OverflowError:
        return -math.inf if value < 0 else math.inf
    except (ValueError, TypeError):
        return math.nan


def solve(value=0):
    """Compute the artifact's result for numeric inputs and CLI strings."""
    number = _number(value)
    if math.isfinite(number) and abs(number) < 2**52:
        number = float(math.trunc(number))
    return 3.0 * number - 7.0
