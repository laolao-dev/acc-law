import re


_ASCII_LOWER = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")


def solve(text: str) -> str:
    """Apply the JavaScript entry point's text rewrites in order."""
    encoded = text.encode("utf-16-le", errors="surrogatepass")
    current = "".join(
        chr(encoded[index] | (encoded[index + 1] << 8))
        for index in range(0, len(encoded), 2)
    )
    current = re.sub(r" +", " ", current).strip(" ")
    current = current.replace("->", ":").replace("<-", "=")
    if current.startswith("[") and current.endswith("]"):
        current = "tag:" + current[1:-1]

    current = " ".join(
        "#" + (token.lstrip("0") or "0")
        if re.fullmatch(r"[0-9]+", token) else token
        for token in current.split(" ")
    )
    current = re.sub(r"([a-z])\1{2,}", r"\1\1", current)
    swap = {"true": "yes", "yes": "true"}
    current = " ".join(swap.get(token, token) for token in current.split(" "))
    if "!" in current:
        current = current.replace("!", "") + " [bang]"

    current = " ".join(
        "~" + token[:0:-1] if token.startswith("~") else token
        for token in current.split(" ")
    )
    current = re.sub(r"/+", "/", current)
    tokens = []
    for token in current.split(" "):
        head, separator, tail = token.partition("@")
        tokens.append(head + separator + tail.translate(_ASCII_LOWER))
    current = " ".join(tokens)

    while "()" in current:
        current = current.replace("()", "")
    current = current.strip(" ")
    if not current:
        return "<empty>"
    if len(current) > 48:
        current = current[:45] + "..."
    return current.encode("utf-16-le", errors="surrogatepass").decode(
        "utf-16-le", errors="surrogatepass"
    )
