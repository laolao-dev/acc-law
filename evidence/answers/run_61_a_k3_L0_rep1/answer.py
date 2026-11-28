import math
import re


def solve(x):
    """Evaluate the JavaScript piecewise function for scalar inputs."""
    if x is None:
        number = 0.0
    elif isinstance(x, str):
        text = x.strip("\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003"
                       "\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028"
                       "\u2029\u202f\u205f\u3000\ufeff")
        if not text:
            number = 0.0
        elif re.fullmatch(r"0(?:[xX][0-9a-fA-F]+|[oO][0-7]+|[bB][01]+)", text):
            number = _to_float(int(text, 0))
        elif re.fullmatch(
            r"[+-]?(?:Infinity|(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)", text
        ):
            number = float(text)
        else:
            number = math.nan
    else:
        number = _to_float(x)

    truncated = float(math.trunc(number)) if math.isfinite(number) else number
    if truncated < -25:
        return 3 * truncated - 7
    if truncated < 30:
        return 4 * abs(truncated + 95) - truncated + 19
    shifted = truncated + 75
    return shifted * shifted + 2 * truncated - 14


def _to_float(value):
    try:
        return float(value)
    except OverflowError:
        return -math.inf if value < 0 else math.inf
    except (TypeError, ValueError):
        return math.nan
