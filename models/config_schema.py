"""
Configuration schema models for runtime output projection.
"""
from typing import List, Optional, Literal
from pydantic import BaseModel, Field, ConfigDict


class FieldConfig(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    path: str
    from_path: Optional[str] = Field(default=None, alias="from")
    type: Optional[str] = None
    required: bool = False
    normalize: Optional[str] = None


class ProjectionConfig(BaseModel):
    fields: List[FieldConfig]
    include_confidence: bool = False
    include_provenance: bool = False
    on_missing: Literal["null", "omit", "error"] = "null"
