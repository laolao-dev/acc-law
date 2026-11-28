import re


def solve(text: str) -> str:
    """Normalize a string using the JavaScript entry point's rewrite rules."""
    encoded = text.encode("utf-16-le", errors="surrogatepass")
    text = "".join(
        chr(low | high << 8) for low, high in zip(encoded[::2], encoded[1::2])
    )
    text = re.sub(r" +", " ", text).strip(" ")
    text = text.replace("->", ":").replace("<-", "=")
    if text.startswith("[") and text.endswith("]"):
        text = "tag:" + text[1:-1]

    text = " ".join(
        "#" + (token.lstrip("0") or "0")
        if re.fullmatch(r"[0-9]+", token) else token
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
    text = re.sub(r"/{2,}", "/", text)
    lowered = []
    for token in text.split(" "):
        head, marker, tail = token.partition("@")
        lowered.append(head + marker + re.sub(r"[A-Z]", lambda match: match[0].lower(), tail))
    text = " ".join(lowered)
    while "()" in text:
        text = text.replace("()", "")
    text = text.strip(" ")
    if len(text) > 48:
        text = text[:45] + "..."
    encoded = b"".join(ord(unit).to_bytes(2, "little") for unit in text)
    return encoded.decode("utf-16-le", errors="surrogatepass") or "<empty>"
