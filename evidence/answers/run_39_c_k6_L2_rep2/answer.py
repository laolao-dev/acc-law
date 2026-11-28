import math
import re
from decimal import Decimal


_UNDEFINED = object()
_WORD_MAP = {"true": "yes", "yes": "true"}


def _js_string(value):
    if value is _UNDEFINED:
        return "undefined"
    if value is None:
        return "null"
    if isinstance(value, str):
        return value
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        try:
            number = float(value)
        except OverflowError:
            return "-Infinity" if value < 0 else "Infinity"
        if math.isnan(number):
            return "NaN"
        if math.isinf(number):
            return "-Infinity" if number < 0 else "Infinity"
        if number == 0:
            return "0"
        shortest = Decimal(repr(number))
        if 1e-6 <= abs(number) < 1e21:
            return format(shortest, "f").removesuffix(".0")
        mantissa, exponent = repr(number).split("e")
        return f"{mantissa.removesuffix('.0')}e{int(exponent):+d}"
    if isinstance(value, (list, tuple)):
        return ",".join(
            "" if item is None or item is _UNDEFINED else _js_string(item)
            for item in value
        )
    return "[object Object]"


def solve(value=_UNDEFINED):
    """Return the normalized string for a string or JSON-like input."""
    text = re.sub(r" +", " ", _js_string(value)).strip(" ")
    text = text.replace("->", ":").replace("<-", "=")
    if text.startswith("[") and text.endswith("]"):
        text = "tag:" + text[1:-1]

    tokens = text.split(" ")
    for index, token in enumerate(tokens):
        if re.fullmatch(r"[0-9]+", token):
            tokens[index] = "#" + (token.lstrip("0") or "0")
    text = re.sub(r"([a-z])\1{2,}", r"\1\1", " ".join(tokens))
    return " ".join(_WORD_MAP.get(token, token) for token in text.split(" "))
