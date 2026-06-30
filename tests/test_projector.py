"""
Tests for runtime projection engine.
"""
from models.schema import CanonicalCandidate, SkillItem
from projector import Projector


def test_projection_custom_config():
    candidate = CanonicalCandidate(
        full_name="Krish Kumar",
        emails=["krish@gmail.com", "alt@gmail.com"],
        phones=["+919876543210"],
        skills=[SkillItem(name="C++", confidence=0.95), SkillItem(name="Python", confidence=1.0)]
    )

    config = {
        "fields": [
            {"path": "name", "from": "full_name"},
            {"path": "primary_email", "from": "emails[0]"},
            {"path": "skills_list", "from": "skills[].name"}
        ],
        "include_confidence": False,
        "on_missing": "null"
    }

    projector = Projector(config)
    out = projector.project(candidate)

    assert out["name"] == "Krish Kumar"
    assert out["primary_email"] == "krish@gmail.com"
    assert out["skills_list"] == ["C++", "Python"]
    assert "_confidence" not in out
