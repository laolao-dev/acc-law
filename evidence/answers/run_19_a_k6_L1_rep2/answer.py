import math
import re


def solve(value=0):
    """Evaluate the artifact's piecewise formula on a number or numeric string."""
    if value is None:
        value = 0
    if isinstance(value, str):
        value = re.sub(r'^[\s\ufeff]+|[\s\ufeff]+$', '', value)
        if not value:
            value = 0
        elif re.fullmatch(r'0(?:[xX][0-9a-fA-F]+|[bB][01]+|[oO][0-7]+)', value):
            value = int(value, 0)
        elif not re.fullmatch(
            r'[+-]?(?:Infinity|(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)',
            value,
        ):
            return math.nan
    try:
        number = float(value)
    except OverflowError:
        number = -math.inf if value < 0 else math.inf
    except (TypeError, ValueError):
        return math.nan
    number = float(math.trunc(number)) if math.isfinite(number) else number

    if number < -80:
        return 3 * number - 7
    if number < -35:
        return 4 * abs(number + 95) - number + 19
    if number < 0:
        return (number + 75) * (number + 75) + 2 * number - 14
    if number < 40:
        return -5 * number + 41
    if number < 85:
        return -3 * abs(number + 30) + 2 * number + 53
    return -(number + 10) * (number + 10) - 2 * number + 80
