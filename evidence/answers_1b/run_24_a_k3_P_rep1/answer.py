import math
import re


_JS_SPACE = '\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff'


def solve(x=math.nan):
    """Evaluate the JavaScript formula for primitive inputs."""
    if x is None:
        x = 0
    if isinstance(x, str):
        x = x.strip(_JS_SPACE)
        if not x:
            x = 0
        elif re.fullmatch(r'0(?:[xX][0-9a-fA-F]+|[oO][0-7]+|[bB][01]+)', x):
            x = int(x, 0)
        elif not re.fullmatch(
            r'[+-]?(?:Infinity|(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)', x
        ):
            return math.nan
    try:
        number = float(x)
    except (TypeError, ValueError):
        return math.nan
    except OverflowError:
        number = -math.inf if x < 0 else math.inf

    n = float(math.trunc(number)) if math.isfinite(number) else number
    if n < -25:
        return 3 * n - 7
    if n < 30:
        return 4 * abs(n + 95) - n + 19
    return (n + 75) * (n + 75) + 2 * n - 14
