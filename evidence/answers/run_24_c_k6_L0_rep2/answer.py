import re


def solve(text: str) -> str:
    """Apply the JavaScript solver's rewrites to a text input."""
    current = re.sub(r" +", " ", text).strip(" ")
    current = current.replace("->", ":").replace("<-", "=")
    if current.startswith("[") and current.endswith("]"):
        current = "tag:" + current[1:-1]

    current = " ".join(
        "#" + (token.lstrip("0") or "0")
        if re.fullmatch(r"[0-9]+", token)
        else token
        for token in current.split(" ")
    )
    current = re.sub(r"([a-z])\1{2,}", r"\1\1", current)
    swaps = {"true": "yes", "yes": "true"}
    return " ".join(swaps.get(token, token) for token in current.split(" "))
