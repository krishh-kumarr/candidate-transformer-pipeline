"""
Tests for normalization utilities.
"""
import pytest
from normalizers.phone import normalize_phone
from normalizers.date import normalize_date
from normalizers.skills import normalize_skill
from normalizers.email import normalize_email


def test_normalize_phone():
    assert normalize_phone("9876543210") == "+919876543210"
    assert normalize_phone("+91-9876543210") == "+919876543210"
    assert normalize_phone("+1 (415) 555-2671") == "+14155552671"
    assert normalize_phone(None) is None
    assert normalize_phone("") is None


def test_normalize_date():
    assert normalize_date("Jan 2023") == "2023-01"
    assert normalize_date("01/2023") == "2023-01"
    assert normalize_date("2023-01") == "2023-01"
    assert normalize_date("Present") == "Present"
    assert normalize_date(None) is None


def test_normalize_skill():
    assert normalize_skill("Cpp") == "C++"
    assert normalize_skill("C++") == "C++"
    assert normalize_skill("C Plus Plus") == "C++"
    assert normalize_skill("JS") == "JavaScript"
    assert normalize_skill("Javascript") == "JavaScript"
    assert normalize_skill("Java Script") == "JavaScript"
    assert normalize_skill("ML") == "Machine Learning"


def test_normalize_email():
    assert normalize_email(" KRISH@Gmail.com ") == "krish@gmail.com"
    assert normalize_email("invalid-email") is None
