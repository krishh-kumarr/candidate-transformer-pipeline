"""
Location normalization engine.
Standardizes country names to ISO-3166 alpha-2 codes and infers regions from known cities.
"""
from typing import Dict, Tuple


ISO_3166_MAP = {
    "india": "IN",
    "ind": "IN",
    "in": "IN",
    "united states": "US",
    "united states of america": "US",
    "usa": "US",
    "us": "US",
    "united kingdom": "GB",
    "uk": "GB",
    "great britain": "GB",
    "gb": "GB",
    "canada": "CA",
    "can": "CA",
    "ca": "CA",
    "germany": "DE",
    "deu": "DE",
    "de": "DE",
    "france": "FR",
    "fra": "FR",
    "fr": "FR",
    "australia": "AU",
    "aus": "AU",
    "au": "AU",
    "singapore": "SG",
    "sgp": "SG",
    "sg": "SG",
}

CITY_REGION_MAP = {
    # India
    "chennai": "Tamil Nadu",
    "coimbatore": "Tamil Nadu",
    "madurai": "Tamil Nadu",
    "bangalore": "Karnataka",
    "bengaluru": "Karnataka",
    "mumbai": "Maharashtra",
    "pune": "Maharashtra",
    "delhi": "Delhi",
    "new delhi": "Delhi",
    "hyderabad": "Telangana",
    "kolkata": "West Bengal",
    # USA
    "san francisco": "CA",
    "los angeles": "CA",
    "san jose": "CA",
    "mountain view": "CA",
    "palo alto": "CA",
    "sunnyvale": "CA",
    "new york": "NY",
    "seattle": "WA",
    "redmond": "WA",
    "austin": "TX",
    "dallas": "TX",
    "houston": "TX",
    "boston": "MA",
    "chicago": "IL",
}


def normalize_location(city: str, region: str, country: str) -> Tuple[str, str, str]:
    """Standardizes location components."""
    clean_city = (city or "").strip()
    clean_region = (region or "").strip()
    clean_country = (country or "").strip()

    # Standardize ISO-3166 country
    country_key = clean_country.lower()
    if country_key in ISO_3166_MAP:
        clean_country = ISO_3166_MAP[country_key]

    # Infer region if missing
    if not clean_region and clean_city:
        city_key = clean_city.lower()
        if city_key in CITY_REGION_MAP:
            clean_region = CITY_REGION_MAP[city_key]
            # Also infer country if missing
            if not clean_country:
                if clean_region in {"Tamil Nadu", "Karnataka", "Maharashtra", "Delhi", "Telangana", "West Bengal"}:
                    clean_country = "IN"
                elif clean_region in {"CA", "NY", "WA", "TX", "MA", "IL"}:
                    clean_country = "US"

    return clean_city, clean_region, clean_country
