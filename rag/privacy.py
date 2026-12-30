"""Stop questions that look like they contain personal details."""
import re

# 9 digits, also when written with spaces or hyphens, or an email address.
PERSONAL = re.compile(r"(?<!\d)\d(?:[ -]?\d){8}(?!\d)|[^\s@]+@[^\s@]+\.[^\s@]+")


def has_personal_details(question: str) -> bool:
    return bool(PERSONAL.search(question))
