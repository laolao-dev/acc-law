import math
import re


def solve(value=math.nan):
    """Return the artifact's result for a number, string, bool, or None."""
    if value is None:
        number = 0.0
    elif isinstance(value, str):
        text = value.strip("\t\n\v\f\r \xa0\u1680\u2000\u2001\u2002\u2003"
                           "\u2004\u2005\u2006\u2007\u2008\u2009\u200a"
                           "\u2028\u2029\u202f\u205f\u3000\ufeff")
        if not text:
            number = 0.0
        elif re.fullmatch(r"0(?:[xX][0-9a-fA-F]+|[bB][01]+|[oO][0-7]+)", text):
            return solve(int(text, 0))
        elif re.fullmatch(r"[+-]?(?:Infinity|(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)", text):
            number = float(text)
        else:
            number = math.nan
    else:
        try:
            number = float(value)
        except OverflowError:
            number = -math.inf if value < 0 else math.inf
        except (TypeError, ValueError):
            number = math.nan

    truncated = float(math.trunc(number)) if math.isfinite(number) else number
    if truncated < -80:
        return 3 * truncated - 7
    if truncated < -35:
        return 4 * abs(truncated + 95) - truncated + 19
    if truncated < 0:
        return (truncated + 75) * (truncated + 75) + 2 * truncated - 14
    if truncated < 40:
        return -5 * truncated + 41
    if truncated < 85:
        return -3 * abs(truncated + 30) + 2 * truncated + 53
    return -(truncated + 10) * (truncated + 10) - 2 * truncated + 80
