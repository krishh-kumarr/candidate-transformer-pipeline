"""
Date normalization utility.
Converts heterogeneous date strings into standard YYYY-MM format.
"""
import re
from typing import Optional
from dateutil import parser


def normalize_date(raw_date: Optional[str]) -> Optional[str]:
    """
    Normalizes date strings (e.g., 'Jan 2023', '01/2023', '2023-01', 'Present')
    into standard 'YYYY-MM' format. Never crashes on malformed input.
    """
    if not raw_date or not isinstance(raw_date, str):
        return None

    cleaned = raw_date.strip()
    if not cleaned:
        return None

    lower_cleaned = cleaned.lower()
    if lower_cleaned in {"present", "current", "now", "today", "till date"}:
        return "Present"

    # Match YYYY-MM explicitly
    if re.fullmatch(r"\d{4}-\d{2}", cleaned):
        return cleaned

    # Match MM/YYYY or MM-YYYY
    match_mm_yyyy = re.fullmatch(r"(\d{1,2})[/-](\d{4})", cleaned)
    if match_mm_yyyy:
        month, year = match_mm_yyyy.groups()
        return f"{year}-{int(month):02d}"

    # Match YYYY alone
    if re.fullmatch(r"\d{4}", cleaned):
        return f"{cleaned}-01"

    # Use dateutil parser as robust fallback
    try:
        dt = parser.parse(cleaned, default=parser.parse("2000-01-01"))
        return dt.strftime("%Y-%m")
    except Exception:
        pass

    return cleaned
