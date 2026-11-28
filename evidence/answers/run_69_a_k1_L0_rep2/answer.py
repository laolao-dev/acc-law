import math
import re


def solve(value):
    if value is None:
        number = 0.0
    elif isinstance(value, (int, float)):
        try:
            number = float(value)
        except OverflowError:
            number = -math.inf if value < 0 else math.inf
    elif isinstance(value, str):
        text = value.strip("\t\n\v\f\r \xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff")
        if not text:
            number = 0.0
        elif re.fullmatch(r"0(?:[xX][0-9a-fA-F]+|[oO][0-7]+|[bB][01]+)", text):
            return solve(int(text, 0))
        elif re.fullmatch(r"[+-]?(?:Infinity|(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)", text):
            number = float(text)
        else:
            number = math.nan
    else:
        raise TypeError("expected a number, boolean, string, or None")

    truncated = float(math.trunc(number)) if math.isfinite(number) else number
    return 3.0 * truncated - 7.0
