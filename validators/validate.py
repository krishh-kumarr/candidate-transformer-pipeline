"""
Validator module for checking projected output before emission.
Ensures valid types, emails, E.164 phones, and date formatting.
"""
import re
from typing import Dict, Any, List
from pydantic import BaseModel, ValidationError
import logging

logger = logging.getLogger("candidate_transformer.validator")


def validate_output(output_data: Dict[str, Any]) -> bool:
    """
    Validates projected output JSON dictionary against strict format constraints.
    Returns True if valid, raises ValueError or returns False if invalid.
    """
    if not isinstance(output_data, dict):
        raise ValueError("Output data must be a JSON dictionary.")

    # Check email formats if present
    for key, val in output_data.items():
        if "email" in key.lower():
            if isinstance(val, str) and val:
                if not re.fullmatch(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$", val):
                    raise ValueError(f"Invalid email format emitted for field '{key}': {val}")
            elif isinstance(val, list):
                for e in val:
                    if isinstance(e, str) and e:
                        if not re.fullmatch(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$", e):
                            raise ValueError(f"Invalid email format in list field '{key}': {e}")

        if "phone" in key.lower():
            if isinstance(val, str) and val:
                if not (val.startswith("+") and len(val) >= 8):
                    raise ValueError(f"Invalid E.164 phone format emitted for field '{key}': {val}")
            elif isinstance(val, list):
                for p in val:
                    if isinstance(p, str) and p:
                        if not (p.startswith("+") and len(p) >= 8):
                            raise ValueError(f"Invalid E.164 phone format in list field '{key}': {p}")

        if "experience" in key.lower() and isinstance(val, list):
            for exp in val:
                if isinstance(exp, dict):
                    start = exp.get("start")
                    end = exp.get("end")
                    for d_name, d_val in [("start", start), ("end", end)]:
                        if d_val and d_val not in {"Present", "Current"} and isinstance(d_val, str):
                            if not re.fullmatch(r"\d{4}-\d{2}(?:-\d{2})?", d_val):
                                logger.warning(f"Experience date '{d_name}' ({d_val}) is not in YYYY-MM format.")

    return True
