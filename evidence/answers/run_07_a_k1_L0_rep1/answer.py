import math
import re


def solve(x):
    """Return the JavaScript result for numbers, strings, booleans, and None."""
    if x is None:
        number = 0.0
    elif isinstance(x, str):
        text = x.strip(
            "\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004"
            "\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"
        )
        if not text:
            number = 0.0
        elif re.fullmatch(r"0(?:[xX][0-9a-fA-F]+|[bB][01]+|[oO][0-7]+)", text):
            try:
                number = float(int(text, 0))
            except OverflowError:
                number = math.inf
        elif re.fullmatch(
            r"[+-]?(?:Infinity|(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)",
            text,
        ):
            number = float(text)
        else:
            number = math.nan
    else:
        try:
            number = float(x)
        except OverflowError:
            number = -math.inf if x < 0 else math.inf

    if not math.isfinite(number):
        return number
    return 3 * float(math.trunc(number)) - 7
