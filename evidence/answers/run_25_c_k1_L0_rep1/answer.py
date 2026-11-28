def solve(text: str) -> str:
    """Strip and collapse ASCII spaces, preserving all other characters."""
    return " ".join(part for part in text.split(" ") if part)
