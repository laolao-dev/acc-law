import math
import re


def solve(x=math.nan):
    """Evaluate the solver for numbers and scalar inputs."""
    try:
        if x is None:
            number = 0.0
        elif isinstance(x, str):
            whitespace = ("\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002"
                          "\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a"
                          "\u2028\u2029\u202f\u205f\u3000\ufeff")
            text = x.strip(whitespace)
            decimal = r"[+-]?(?:Infinity|(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)"
            if not text:
                number = 0.0
            elif re.fullmatch(r"0(?:[xX][0-9a-fA-F]+|[bB][01]+|[oO][0-7]+)", text):
                number = float(int(text, 0))
            elif re.fullmatch(decimal, text):
                number = float(text)
            else:
                number = math.nan
        else:
            number = float(x)
    except (ValueError, TypeError):
        number = math.nan
    except OverflowError:
        number = -math.inf if not isinstance(x, str) and x < 0 else math.inf

    n = float(math.trunc(number)) if math.isfinite(number) else number
    if n < -25:
        return 3 * n - 7
    if n < 30:
        return 4 * abs(n + 95) - n + 19
    shifted = n + 75
    return shifted * shifted + 2 * n - 14
