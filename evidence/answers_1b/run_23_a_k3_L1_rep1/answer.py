import math
import re


_JS_WHITESPACE = (
    "\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005"
    "\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"
)


def _number(value):
    if value is None:
        return 0.0
    try:
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            text = value.strip(_JS_WHITESPACE)
            if not text:
                return 0.0
            if re.fullmatch(r"0(?:[xX][0-9a-fA-F]+|[oO][0-7]+|[bB][01]+)", text):
                return float(int(text, 0))
            decimal = r"[+-]?(?:Infinity|(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)"
            if re.fullmatch(decimal, text):
                return float(text)
    except OverflowError:
        return -math.inf if isinstance(value, int) and value < 0 else math.inf
    return math.nan


def solve(value):
    """Compute the artifact's numeric result for a scalar input."""
    number = _number(value)
    truncated = float(math.trunc(number)) if math.isfinite(number) else number
    if truncated < -25:
        return 3 * truncated - 7
    if truncated < 30:
        return (4 * abs(truncated + 95) - truncated) + 19
    return ((truncated + 75) * (truncated + 75) + 2 * truncated) - 14
