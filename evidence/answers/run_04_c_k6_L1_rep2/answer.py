import re


def solve(raw: str) -> str:
    """Normalize text exactly as the JavaScript CLI does."""
    text = re.sub(r" +", " ", raw).strip(" ")
    text = text.replace("->", ":").replace("<-", "=")
    if text.startswith("[") and text.endswith("]"):
        text = "tag:" + text[1:-1]

    text = " ".join(
        "#" + (token.lstrip("0") or "0")
        if token.isascii() and token.isdecimal()
        else token
        for token in text.split(" ")
    )
    text = re.sub(r"([a-z])\1{2,}", r"\1\1", text)
    swaps = {"true": "yes", "yes": "true"}
    return " ".join(swaps.get(token, token) for token in text.split(" "))
