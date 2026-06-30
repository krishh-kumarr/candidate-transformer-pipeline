"""
Canonical data models representing a normalized, deduplicated candidate profile.
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class ProvenanceItem(BaseModel):
    """Tracks the source and confidence of an extracted value."""
    source: str
    confidence: float
    method: Optional[str] = "parser"


class SkillItem(BaseModel):
    name: str
    confidence: float = 1.0
    sources: List[str] = Field(default_factory=list)


class ExperienceItem(BaseModel):
    company: str
    title: str
    start: Optional[str] = ""
    end: Optional[str] = ""
    summary: Optional[str] = ""
    confidence: float = 1.0
    source: Optional[str] = ""


class EducationItem(BaseModel):
    institution: str
    degree: Optional[str] = ""
    field: Optional[str] = ""
    end_year: Optional[str] = ""
    confidence: float = 1.0
    source: Optional[str] = ""


class Location(BaseModel):
    city: Optional[str] = ""
    region: Optional[str] = ""
    country: Optional[str] = ""


class Links(BaseModel):
    linkedin: Optional[str] = ""
    github: Optional[str] = ""
    portfolio: Optional[str] = ""
    other: List[str] = Field(default_factory=list)


class CanonicalCandidate(BaseModel):
    candidate_id: str = ""
    full_name: Optional[str] = None
    emails: List[str] = Field(default_factory=list)
    phones: List[str] = Field(default_factory=list)
    location: Location = Field(default_factory=Location)
    links: Links = Field(default_factory=Links)
    headline: Optional[str] = ""
    years_experience: Optional[float] = 0.0
    skills: List[SkillItem] = Field(default_factory=list)
    experience: List[ExperienceItem] = Field(default_factory=list)
    education: List[EducationItem] = Field(default_factory=list)
    provenance: List[Dict[str, Any]] = Field(default_factory=list)
    overall_confidence: Optional[float] = 1.0

    # Tracks field-level provenance and confidence scores:
    # e.g., {"full_name": {"source": "ATS", "confidence": 1.0}, ...}
    field_metadata: Dict[str, Any] = Field(default_factory=dict)
