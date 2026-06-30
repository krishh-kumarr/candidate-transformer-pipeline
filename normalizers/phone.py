"""
Phone number normalization utility.
Converts various phone number formats into standard E.164 format (+919876543210, +14155552671).
"""
import re
from typing import Optional
import phonenumbers


def normalize_phone(raw_phone: Optional[str], default_region: str = "IN") -> Optional[str]:
    """
    Normalizes a phone number string to E.164 format.
    Never crashes on malformed input. Returns None or cleaned string if parsing fails.
    """
    if not raw_phone or not isinstance(raw_phone, str):
        return None

    cleaned = raw_phone.strip()
    if not cleaned:
        return None

    # Try parsing with phonenumbers
    try:
        # If number doesn't start with '+', try default_region first
        parsed = phonenumbers.parse(cleaned, default_region)
        if phonenumbers.is_possible_number(parsed) or phonenumbers.is_valid_number(parsed):
            return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
    except Exception:
        pass

    # If parsing with default_region fails, try US
    if default_region != "US":
        try:
            parsed = phonenumbers.parse(cleaned, "US")
            if phonenumbers.is_possible_number(parsed) or phonenumbers.is_valid_number(parsed):
                return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
        except Exception:
            pass

    # Fallback regex cleaning: extract all digits and '+'
    digits_only = re.sub(r"[^\d+]", "", cleaned)
    if not digits_only:
        return None

    if digits_only.startswith("+") and len(digits_only) >= 10:
        return digits_only
    elif len(digits_only) == 10:
        # Default 10 digits to country code +91 as per assignment prompt example
        return f"+91{digits_only}"
    elif len(digits_only) == 11 and digits_only.startswith("1"):
        return f"+{digits_only}"
    elif len(digits_only) == 12 and digits_only.startswith("91"):
        return f"+{digits_only}"

    return digits_only if len(digits_only) >= 7 else None
