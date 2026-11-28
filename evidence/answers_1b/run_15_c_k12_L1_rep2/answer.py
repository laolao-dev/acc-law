import re


def solve(raw: str) -> str:
    """Normalize a string with the same UTF-16 indexing as JavaScript."""
    encoded = raw.encode("utf-16-le", "surrogatepass")
    text = "".join(
        chr(encoded[index] | (encoded[index + 1] << 8))
        for index in range(0, len(encoded), 2)
    )
    text = re.sub(r" +", " ", text).strip(" ")
    text = text.replace("->", ":").replace("<-", "=")
    if text.startswith("[") and text.endswith("]"):
        text = "tag:" + text[1:-1]

    text = " ".join(
        "#" + (token.lstrip("0") or "0")
        if token.isascii() and token.isdecimal() else token
        for token in text.split(" ")
    )
    text = re.sub(r"([a-z])\1{2,}", r"\1\1", text)
    swaps = {"true": "yes", "yes": "true"}
    text = " ".join(swaps.get(token, token) for token in text.split(" "))
    if "!" in text:
        text = text.replace("!", "") + " [bang]"

    text = " ".join(
        "~" + token[:0:-1] if token.startswith("~") else token
        for token in text.split(" ")
    )
    text = re.sub(r"/+", "/", text)
    lowercase = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")
    tokens = []
    for token in text.split(" "):
        prefix, marker, suffix = token.partition("@")
        tokens.append(prefix + marker + suffix.translate(lowercase))
    text = " ".join(tokens)
    while "()" in text:
        text = text.replace("()", "")
    text = text.strip(" ")
    if not text:
        return "<empty>"
    if len(text) > 48:
        text = text[:45] + "..."

    return b"".join(ord(unit).to_bytes(2, "little") for unit in text).decode(
        "utf-16-le", "surrogatepass"
    )
