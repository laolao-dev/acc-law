import re


def solve(text: str) -> str:
    """Apply the artifact's ordered rewrites to a string."""
    encoded = text.encode("utf-16-le", "surrogatepass")
    cur = "".join(chr(low + 256 * high) for low, high in zip(encoded[::2], encoded[1::2]))
    cur = re.sub(r" +", " ", cur).strip(" ")
    cur = cur.replace("->", ":").replace("<-", "=")
    if cur.startswith("[") and cur.endswith("]"):
        cur = "tag:" + cur[1:-1]
    cur = " ".join(
        "#" + (token.lstrip("0") or "0") if re.fullmatch(r"[0-9]+", token) else token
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
    cur = re.sub(r"/{2,}", "/", cur)
    parts = []
    for token in cur.split(" "):
        head, separator, tail = token.partition("@")
        tail = re.sub(r"[A-Z]", lambda match: match[0].lower(), tail)
        parts.append(head + separator + tail)
    cur = " ".join(parts)
    while "()" in cur:
        cur = cur.replace("()", "")
    cur = cur.strip(" ") or "<empty>"
    if len(cur) > 48:
        cur = cur[:45] + "..."
    return b"".join(ord(unit).to_bytes(2, "little") for unit in cur).decode(
        "utf-16-le", "surrogatepass"
    )
