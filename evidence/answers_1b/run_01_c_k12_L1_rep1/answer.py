import math
import re
from decimal import Decimal


_UNDEFINED = object()
_ASCII_LOWER = str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz')


def _js_string(value):
    if value is _UNDEFINED:
        return 'undefined'
    if value is None:
        return 'null'
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, str):
        return value
    if isinstance(value, (int, float)):
        try:
            number = float(value)
        except OverflowError:
            return '-Infinity' if value < 0 else 'Infinity'
        if not math.isfinite(number):
            return 'NaN' if math.isnan(number) else ('-Infinity' if number < 0 else 'Infinity')
        if not number:
            return '0'
        mantissa, separator, exponent = repr(number).partition('e')
        if 1e-6 <= abs(number) < 1e21:
            return format(Decimal(repr(number)), 'f').removesuffix('.0')
        return f'{mantissa.removesuffix(".0")}e{int(exponent):+d}' if separator else mantissa
    if isinstance(value, (list, tuple)):
        return ','.join('' if item is None else _js_string(item) for item in value)
    return '[object Object]'


def solve(raw=_UNDEFINED):
    """Apply the artifact's ordered text rewrites to a JavaScript-style input."""
    encoded = _js_string(raw).encode('utf-16-le', errors='surrogatepass')
    text = ''.join(chr(low | (high << 8)) for low, high in zip(encoded[::2], encoded[1::2]))
    text = re.sub(r' +', ' ', text).strip(' ')
    text = text.replace('->', ':').replace('<-', '=')
    if text.startswith('[') and text.endswith(']'):
        text = 'tag:' + text[1:-1]

    text = ' '.join(
        '#' + (word.lstrip('0') or '0') if re.fullmatch(r'[0-9]+', word) else word
        for word in text.split(' ')
    )
    text = re.sub(r'([a-z])\1{2,}', r'\1\1', text)
    swaps = {'true': 'yes', 'yes': 'true'}
    text = ' '.join(swaps.get(word, word) for word in text.split(' '))
    if '!' in text:
        text = text.replace('!', '') + ' [bang]'
    text = ' '.join(word[0] + word[:0:-1] if word.startswith('~') else word
                    for word in text.split(' '))
    text = re.sub(r'/+', '/', text)

    words = []
    for word in text.split(' '):
        prefix, at, suffix = word.partition('@')
        words.append(prefix + at + suffix.translate(_ASCII_LOWER))
    text = ' '.join(words)
    while '()' in text:
        text = text.replace('()', '')
    text = text.strip(' ')
    if not text:
        return '<empty>'
    if len(text) > 48:
        text = text[:45] + '...'
    return b''.join(ord(unit).to_bytes(2, 'little') for unit in text).decode(
        'utf-16-le', errors='surrogatepass'
    )
