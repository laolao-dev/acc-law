import re
from decimal import Decimal


def _js_number(value):
    try:
        number = float(value)
    except OverflowError:
        return '-Infinity' if value < 0 else 'Infinity'
    if number == 0:
        return '0'
    if number != number:
        return 'NaN'
    if abs(number) == float('inf'):
        return '-Infinity' if number < 0 else 'Infinity'

    text = repr(number)
    if 1e-6 <= abs(number) < 1e21:
        fixed = format(Decimal(text), 'f')
        return fixed.rstrip('0').rstrip('.') if '.' in fixed else fixed
    mantissa, exponent = text.split('e')
    return f'{mantissa.removesuffix(".0")}e{int(exponent):+d}'


def _js_string(value):
    if isinstance(value, str):
        return value
    if value is None:
        return 'null'
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, (int, float)):
        return _js_number(value)
    if isinstance(value, (list, tuple)):
        return ','.join('' if item is None else _js_string(item) for item in value)
    if isinstance(value, dict):
        if 'toString' in value:
            raise TypeError('Cannot convert object to primitive value')
        return '[object Object]'
    raise TypeError('Expected a JavaScript-compatible value')


def solve(value='undefined'):
    """Coerce a JSON-like value to text, then collapse and trim ASCII spaces."""
    return re.sub(r' +', ' ', _js_string(value)).strip(' ')
