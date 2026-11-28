import re


def solve(text: str) -> str:
    """Normalize text using the JavaScript entry point's rules."""
    normalized = re.sub(r" +", " ", text).strip(" ")
    normalized = normalized.replace("->", ":").replace("<-", "=")
    if normalized.startswith("[") and normalized.endswith("]"):
        return "tag:" + normalized[1:-1]
    return normalized
