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
    if isinstance(value, (int, float)):
        try:
            number = float(value)
        except OverflowError:
            return "Infinity" if value > 0 else "-Infinity"
        if math.isnan(number):
            return "NaN"
        if math.isinf(number):
            return "Infinity" if number > 0 else "-Infinity"
        if number == 0:
            return "0"
        mantissa, separator, exponent = repr(number).partition("e")
        if 1e-6 <= abs(number) < 1e21:
            return format(Decimal(repr(number)), "f").removesuffix(".0")
        return mantissa.removesuffix(".0") + (f"e{int(exponent):+d}" if separator else "")
    if isinstance(value, (list, tuple)):
        return ",".join("" if item is None else _js_string(item) for item in value)
    return "[object Object]"


def solve(raw) -> str:
    """Apply the artifact's ordered text rewrites and output length limit."""
    encoded = _js_string(raw).encode("utf-16-le", "surrogatepass")
    text = "".join(chr(low | (high << 8)) for low, high in zip(encoded[::2], encoded[1::2]))
    text = re.sub(r" +", " ", text).strip(" ")
    text = text.replace("->", ":").replace("<-", "=")
    if text.startswith("[") and text.endswith("]"):
        text = "tag:" + text[1:-1]
    text = " ".join(
        "#" + (token.lstrip("0") or "0") if re.fullmatch(r"[0-9]+", token) else token
        for token in text.split(" ")
    )
    text = re.sub(r"([a-z])\1{2,}", r"\1\1", text)
    swaps = {"true": "yes", "yes": "true"}
    text = " ".join(swaps.get(token, token) for token in text.split(" "))
    if "!" in text:
        text = text.replace("!", "") + " [bang]"
    text = " ".join("~" + token[:0:-1] if token.startswith("~") else token for token in text.split(" "))
    text = re.sub(r"/+", "/", text)
    lowercase_ascii = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")
    tokens = []
    for token in text.split(" "):
        prefix, at, suffix = token.partition("@")
        tokens.append(prefix + at + suffix.translate(lowercase_ascii))
    text = " ".join(tokens)
    while "()" in text:
        text = text.replace("()", "")
    text = text.strip(" ") or "<empty>"
    if len(text) > 48:
        text = text[:45] + "..."
    return text.encode("utf-16-le", "surrogatepass").decode("utf-16-le", "surrogatepass")
