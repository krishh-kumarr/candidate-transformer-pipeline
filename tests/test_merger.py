"""
Tests for merger and conflict resolution engine.
"""
from merger import MergeEngine
from models.schema import CanonicalCandidate


def test_merge_engine_conflict_resolution():
    records = [
        {
            "name": "Krish From CSV",
            "email": "krish@csv.com",
            "source_type": "Recruiter CSV",
            "source_file": "rec.csv",
            "skills": ["Cpp", "JS"]
        },
        {
            "name": "Krish From ATS",
            "email": "krish@ats.com",
            "source_type": "ATS JSON",
            "source_file": "ats.json",
            "skills": ["C++", "Python"]
        }
    ]
    merger = MergeEngine()
    candidate: CanonicalCandidate = merger.merge_records(records)

    # ATS JSON (score 1.0) wins over Recruiter CSV (score 0.95) for name
    assert candidate.full_name == "Krish From ATS"
    assert len(candidate.emails) == 2
    skill_names = {s.name for s in candidate.skills}
    assert "C++" in skill_names
    assert "JavaScript" in skill_names
    assert "Python" in skill_names


def test_years_experience_calculation():
    records = [
        {
            "name": "Alex",
            "source_type": "Resume",
            "experience": [
                {"company": "Corp A", "title": "Dev", "start": "2020-01", "end": "2022-01"},
                {"company": "Corp B", "title": "Senior Dev", "start": "2022-01", "end": "2025-01"}
            ]
        }
    ]
    merger = MergeEngine()
    candidate = merger.merge_records(records)
    assert candidate.years_experience == 5.0
    assert candidate.field_metadata["years_experience"]["method"] == "calculated_from_experience"


def test_per_field_provenance_metadata():
    records = [
        {
            "name": "Sam",
            "source_type": "ATS JSON",
            "source_file": "ats.json",
            "location": {"city": "Austin", "country": "USA"}
        }
    ]
    merger = MergeEngine()
    candidate = merger.merge_records(records)
    for field in ["candidate_id", "full_name", "location", "years_experience", "skills"]:
        assert field in candidate.field_metadata
        meta = candidate.field_metadata[field]
        assert "source" in meta
        assert "confidence" in meta
        assert "method" in meta

