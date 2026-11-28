import re


def solve(text: str) -> str:
    """Normalize a string using the rules in original/program.js."""
    result = re.sub(r" +", " ", text).strip(" ")
    result = result.replace("->", ":").replace("<-", "=")
    if result.startswith("[") and result.endswith("]"):
        result = "tag:" + result[1:-1]
    return result
