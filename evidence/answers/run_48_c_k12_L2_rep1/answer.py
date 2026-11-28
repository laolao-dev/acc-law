import math
import re
from decimal import Decimal


_UNDEFINED = object()
_ASCII_LOWER = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")
_TOKEN_SWAP = {"true": "yes", "yes": "true"}


def _js_string(value):
    if isinstance(value, str):
        return value
    if value is _UNDEFINED:
        return "undefined"
    if value is None:
        return "null"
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
        decimal = Decimal(repr(number)).normalize()
        return format(decimal, "f" if 1e-6 <= abs(number) < 1e21 else "e")
    if isinstance(value, (list, tuple)):
        return ",".join("" if item is None else _js_string(item) for item in value)
    return "[object Object]"


def solve(value=_UNDEFINED):
    """Normalize text using the JavaScript solver's UTF-16 indexing."""
    raw = _js_string(value).encode("utf-16-le", "surrogatepass")
    text = "".join(chr(raw[index] | raw[index + 1] << 8) for index in range(0, len(raw), 2))
    text = re.sub(r" +", " ", text).strip(" ").replace("->", ":").replace("<-", "=")
    if text.startswith("[") and text.endswith("]"):
        text = "tag:" + text[1:-1]

    words = text.split(" ")
    for index, word in enumerate(words):
        if word and all("0" <= char <= "9" for char in word):
            words[index] = "#" + (word.lstrip("0") or "0")
    text = re.sub(r"([a-z])\1{2,}", r"\1\1", " ".join(words))
    text = " ".join(_TOKEN_SWAP.get(word, word) for word in text.split(" "))
    if "!" in text:
        text = text.replace("!", "") + " [bang]"

    words = text.split(" ")
    for index, word in enumerate(words):
        if word.startswith("~"):
            words[index] = "~" + word[:0:-1]
    text = re.sub(r"/+", "/", " ".join(words))

    words = text.split(" ")
    for index, word in enumerate(words):
        prefix, marker, suffix = word.partition("@")
        words[index] = prefix + marker + suffix.translate(_ASCII_LOWER)
    text = " ".join(words)
    while "()" in text:
        text = text.replace("()", "")
    text = text.strip(" ") or "<empty>"
    if len(text) > 48:
        text = text[:45] + "..."

    return b"".join(ord(char).to_bytes(2, "little") for char in text).decode("utf-16-le", "surrogatepass")


main = solve
