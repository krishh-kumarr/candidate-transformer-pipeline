"""
Parsers for heterogeneous structured and unstructured candidate data sources.
"""
from .base import BaseParser
from .csv_parser import CSVParser
from .ats_parser import ATSParser
from .resume_parser import ResumeParser
from .notes_parser import NotesParser

__all__ = [
    "BaseParser",
    "CSVParser",
    "ATSParser",
    "ResumeParser",
    "NotesParser",
]
