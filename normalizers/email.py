"""
Email normalization utility.
Cleans whitespace, validates basic structure, and converts to lowercase.
"""
import re
from typing import Optional, List


def normalize_email(raw_email: Optional[str]) -> Optional[str]:
    """
    Normalizes an email address to lowercase and strips extraneous spaces.
    Never crashes on malformed input.
    """
    if not raw_email or not isinstance(raw_email, str):
        return None

    cleaned = raw_email.strip().lower()
    if not cleaned:
        return None

    # Remove any trailing dot or surrounding punctuation
    cleaned = cleaned.strip(".,;:<>()[]\"'")

    # Basic email format check
    if re.fullmatch(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$", cleaned):
        return cleaned

    return None


def normalize_emails_list(emails: List[str]) -> List[str]:
    """Normalizes and deduplicates a list of email strings."""
    if not emails or not isinstance(emails, list):
        return []

    seen = set()
    result = []
    for email in emails:
        norm = normalize_email(email)
        if norm and norm not in seen:
            seen.add(norm)
            result.append(norm)
    return result
