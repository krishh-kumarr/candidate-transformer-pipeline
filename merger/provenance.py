"""
Provenance tracking helper.
Constructs standard provenance metadata for candidate attributes.
"""
from typing import Optional, Dict, Any
from models.schema import ProvenanceItem


def create_provenance_item(source_name: str, confidence: float, method: Optional[str] = "parser") -> Dict[str, Any]:
    """Returns a dictionary representation of a ProvenanceItem."""
    return ProvenanceItem(
        source=source_name,
        confidence=confidence,
        method=method or "parser"
    ).model_dump()
