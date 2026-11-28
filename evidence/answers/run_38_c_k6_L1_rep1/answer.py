import math
import re
from decimal import Decimal


def _js_string(value):
    if isinstance(value, str):
        return value
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (list, tuple)):
        return ",".join("" if item is None else _js_string(item) for item in value)
    if isinstance(value, (int, float)):
        try:
            number = float(value)
        except OverflowError:
            number = math.inf if value > 0 else -math.inf
        if math.isnan(number):
            return "NaN"
        if math.isinf(number):
            return "Infinity" if number > 0 else "-Infinity"
        if number == 0:
            return "0"
        digits = Decimal(repr(number))
        if 1e-6 <= abs(number) < 1e21:
            fixed = format(digits, "f")
            return fixed.rstrip("0").rstrip(".") if "." in fixed else fixed
        mantissa, exponent = format(digits, "e").split("e")
        return f"{mantissa}e{int(exponent):+d}"
    return "[object Object]"


def solve(value):
    """Apply the artifact's text rewrite to a string or JSON-like value."""
    text = re.sub(r" +", " ", _js_string(value)).strip(" ")
    text = text.replace("->", ":").replace("<-", "=")
    if text.startswith("[") and text.endswith("]"):
        text = "tag:" + text[1:-1]

    tokens = text.split(" ")
    for index, token in enumerate(tokens):
        if token.isascii() and token.isdecimal():
            tokens[index] = "#" + (token.lstrip("0") or "0")

    text = re.sub(r"([a-z])\1{2,}", r"\1\1", " ".join(tokens))
    swap = {"yes": "true", "true": "yes"}
    return " ".join(swap.get(token, token) for token in text.split(" "))
