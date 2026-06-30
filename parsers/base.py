"""
Abstract Base Parser ensuring zero-crash resilience and standardized output format.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List
import os
import logging

logger = logging.getLogger("candidate_transformer.parsers")


class BaseParser(ABC):
    """
    Abstract base class for all parsers.
    Guarantees that parsing never crashes the application.
    """

    def __init__(self, source_name: str):
        self.source_name = source_name

    @abstractmethod
    def _parse_impl(self, file_path: str) -> List[Dict[str, Any]]:
        """Internal parsing logic implemented by specific subclasses."""
        pass

    def parse(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Safely parses the input file at `file_path`.
        Returns a list of standardized dictionary records.
        Catches any exception, logs a warning, and returns an empty list or partial data.
        """
        try:
            results = self._parse_impl(file_path)
            if not isinstance(results, list):
                results = [results]
            
            # Ensure every returned record adheres to common base dictionary keys
            standardized = []
            for item in results:
                if not isinstance(item, dict):
                    continue
                record = {
                    "name": item.get("name"),
                    "email": item.get("email"),
                    "phone": item.get("phone"),
                    "skills": item.get("skills") or [],
                    "experience": item.get("experience") or [],
                    "education": item.get("education") or [],
                    "location": item.get("location") or {},
                    "links": item.get("links") or {},
                    "headline": item.get("headline"),
                    "years_experience": item.get("years_experience"),
                    "source_file": os.path.basename(file_path),
                    "source_type": self.source_name,
                }
                # Preserve any extra fields parsed
                for k, v in item.items():
                    if k not in record:
                        record[k] = v
                standardized.append(record)
            return standardized
        except Exception as e:
            logger.warning(f"[{self.source_name}] Error parsing source '{file_path}': {e}. Returning empty records to prevent crash.")
            return []
