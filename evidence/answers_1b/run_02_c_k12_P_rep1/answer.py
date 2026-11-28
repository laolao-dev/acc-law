import re


_ASCII_LOWER = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")


def solve(text: str) -> str:
    """Apply the JavaScript solve function's rewrites to string input."""
    encoded = text.encode("utf-16-le", "surrogatepass")
    current = "".join(
        chr(encoded[offset] | (encoded[offset + 1] << 8))
        for offset in range(0, len(encoded), 2)
    )

    current = re.sub(r" +", " ", current).strip(" ")
    current = current.replace("->", ":").replace("<-", "=")
    if current.startswith("[") and current.endswith("]"):
        current = "tag:" + current[1:-1]
    current = " ".join(
        "#" + (token.lstrip("0") or "0") if re.fullmatch(r"[0-9]+", token) else token
        for token in current.split(" ")
    )
    current = re.sub(r"([a-z])\1{2,}", r"\1\1", current)
    swaps = {"true": "yes", "yes": "true"}
    current = " ".join(swaps.get(token, token) for token in current.split(" "))
    if "!" in current:
        current = current.replace("!", "") + " [bang]"
    current = " ".join(
        "~" + token[:0:-1] if token.startswith("~") else token
        for token in current.split(" ")
    )
    current = re.sub(r"/+", "/", current)
    tokens = []
    for token in current.split(" "):
        prefix, separator, suffix = token.partition("@")
        tokens.append(prefix + separator + suffix.translate(_ASCII_LOWER))
    current = " ".join(tokens)

    while "()" in current:
        current = current.replace("()", "")
    current = current.strip(" ")
    if not current:
        return "<empty>"
    if len(current) > 48:
        current = current[:45] + "..."
    return b"".join(ord(unit).to_bytes(2, "little") for unit in current).decode(
        "utf-16-le", "surrogatepass"
    )
