import re
from decimal import Decimal


def _js_string(value):
    if isinstance(value, str):
        return value
    if value is None:
        return 'null'
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, (list, tuple)):
        return ','.join('' if item is None else _js_string(item) for item in value)
    if isinstance(value, dict):
        return '[object Object]'
    if isinstance(value, (int, float)):
        try:
            number = float(value)
        except OverflowError:
            return '-Infinity' if value < 0 else 'Infinity'
        if number != number:
            return 'NaN'
        if abs(number) == float('inf'):
            return '-Infinity' if number < 0 else 'Infinity'
        if number == 0:
            return '0'
        digits = repr(number)
        if 1e-6 <= abs(number) < 1e21:
            return format(Decimal(digits), 'f').removesuffix('.0')
        mantissa, exponent = digits.split('e')
        return f'{mantissa}e{int(exponent):+d}'
    return str(value)


def solve(raw):
    """Run the artifact's ordered text rewrites."""
    encoded = _js_string(raw).encode('utf-16-le', errors='surrogatepass')
    text = ''.join(chr(encoded[index] | (encoded[index + 1] << 8))
                   for index in range(0, len(encoded), 2))
    text = re.sub(' +', ' ', text).strip(' ')
    text = text.replace('->', ':').replace('<-', '=')
    if text.startswith('[') and text.endswith(']'):
        text = 'tag:' + text[1:-1]
    text = ' '.join(
        '#' + (token.lstrip('0') or '0') if re.fullmatch('[0-9]+', token) else token
        for token in text.split(' ')
    )
    text = re.sub(r'([a-z])\1{2,}', r'\1\1', text)
    swap = {'true': 'yes', 'yes': 'true'}
    text = ' '.join(swap.get(token, token) for token in text.split(' '))
    if '!' in text:
        text = text.replace('!', '') + ' [bang]'
    text = ' '.join('~' + token[:0:-1] if token.startswith('~') else token
                    for token in text.split(' '))
    text = re.sub('/+', '/', text)
    lowercase_ascii = str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz')
    tokens = []
    for token in text.split(' '):
        prefix, at, suffix = token.partition('@')
        tokens.append(prefix + at + suffix.translate(lowercase_ascii))
    text = ' '.join(tokens)
    while '()' in text:
        text = text.replace('()', '')
    text = text.strip(' ') or '<empty>'
    if len(text) > 48:
        text = text[:45] + '...'
    return text.encode('utf-16-le', errors='surrogatepass').decode('utf-16-le', errors='surrogatepass')
