import re


def solve(text: str) -> str:
    """Normalize the text accepted by the JavaScript CLI."""
    result = re.sub(r" +", " ", text).strip(" ")
    result = result.replace("->", ":").replace("<-", "=")
    if result.startswith("[") and result.endswith("]"):
        return "tag:" + result[1:-1]
    return result
