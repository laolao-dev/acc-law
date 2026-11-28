import re


def solve(text: str) -> str:
    """Collapse runs of ASCII spaces and remove them from both ends."""
    return re.sub(r" +", " ", text.strip(" "))
