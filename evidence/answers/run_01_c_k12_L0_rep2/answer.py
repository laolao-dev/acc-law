import re


_ASCII_LOWER = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")


def solve(text: str) -> str:
    """Apply the artifact's ordered rewrites to a string input."""
    encoded = text.encode("utf-16-le", "surrogatepass")
    cur = "".join(
        chr(encoded[index] | (encoded[index + 1] << 8))
        for index in range(0, len(encoded), 2)
    )
    cur = re.sub(r" +", " ", cur).strip(" ")
    cur = cur.replace("->", ":").replace("<-", "=")
    if cur.startswith("[") and cur.endswith("]"):
        cur = "tag:" + cur[1:-1]

    cur = " ".join(
        "#" + (token.lstrip("0") or "0")
        if re.fullmatch(r"[0-9]+", token) else token
        for token in cur.split(" ")
    )
    cur = re.sub(r"([a-z])\1{2,}", r"\1\1", cur)
    swaps = {"true": "yes", "yes": "true"}
    cur = " ".join(swaps.get(token, token) for token in cur.split(" "))
    if "!" in cur:
        cur = cur.replace("!", "") + " [bang]"

    cur = " ".join(
        "~" + token[:0:-1] if token.startswith("~") else token
        for token in cur.split(" ")
    )
    cur = re.sub(r"/+", "/", cur)
    parts = []
    for token in cur.split(" "):
        head, separator, tail = token.partition("@")
        parts.append(head + separator + tail.translate(_ASCII_LOWER))
    cur = " ".join(parts)

    while "()" in cur:
        cur = cur.replace("()", "")
    cur = cur.strip(" ")
    if not cur:
        return "<empty>"
    if len(cur) > 48:
        cur = cur[:45] + "..."

    return cur.encode("utf-16-le", "surrogatepass").decode("utf-16-le", "surrogatepass")
