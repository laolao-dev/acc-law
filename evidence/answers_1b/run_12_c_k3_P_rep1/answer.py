import re


def solve(text: str) -> str:
    """Apply the artifact's transformation to a text input."""
    normalized = re.sub(r" +", " ", text).strip(" ")
    normalized = normalized.replace("->", ":").replace("<-", "=")
    if normalized.startswith("[") and normalized.endswith("]"):
        return "tag:" + normalized[1:-1]
    return normalized
