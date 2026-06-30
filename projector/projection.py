"""
Runtime Projection Engine.
Transforms a canonical candidate model into a user-specified JSON output structure
without code modifications.
"""
import re
from typing import Dict, Any, List, Optional
from models.schema import CanonicalCandidate
from models.config_schema import ProjectionConfig, FieldConfig
from normalizers.phone import normalize_phone
from normalizers.skills import normalize_skill


class Projector:
    def __init__(self, config: ProjectionConfig | Dict[str, Any]):
        if isinstance(config, dict):
            self.config = ProjectionConfig(**config)
        else:
            self.config = config

    def _extract_path(self, candidate: CanonicalCandidate, query_path: str) -> Any:
        """Resolves JSON path queries (e.g. emails[0], skills[].name, location.city)."""
        data = candidate.model_dump()

        # Handle array indexing: e.g. emails[0], phones[0]
        match_idx = re.fullmatch(r"([a-zA-Z0-9_]+)\[(\d+)\]", query_path)
        if match_idx:
            key, idx_str = match_idx.groups()
            idx = int(idx_str)
            lst = data.get(key, [])
            if isinstance(lst, list) and len(lst) > idx:
                return lst[idx]
            return None

        # Handle array property mapping: e.g. skills[].name
        match_arr_prop = re.fullmatch(r"([a-zA-Z0-9_]+)\[\]\.([a-zA-Z0-9_]+)", query_path)
        if match_arr_prop:
            key, subprop = match_arr_prop.groups()
            lst = data.get(key, [])
            if isinstance(lst, list):
                return [item.get(subprop) for item in lst if isinstance(item, dict) and subprop in item]
            return []

        # Handle nested property: e.g. location.city
        if "." in query_path:
            parts = query_path.split(".")
            curr = data
            for part in parts:
                if isinstance(curr, dict) and part in curr:
                    curr = curr[part]
                else:
                    return None
            return curr

        # Standard top-level property
        return data.get(query_path)

    def _apply_normalization(self, val: Any, strategy: Optional[str]) -> Any:
        if val is None or not strategy:
            return val

        strategy_lower = strategy.lower()
        if strategy_lower in {"e164", "phone"}:
            if isinstance(val, list):
                return [normalize_phone(str(v)) for v in val if v]
            return normalize_phone(str(val))
        elif strategy_lower in {"canonical", "skills"}:
            if isinstance(val, list):
                return [normalize_skill(str(v)) for v in val if v]
            return normalize_skill(str(val))
        elif strategy_lower == "lowercase":
            if isinstance(val, list):
                return [str(v).lower() for v in val]
            return str(val).lower()

        return val

    def project(self, candidate: CanonicalCandidate) -> Dict[str, Any]:
        """Projects the canonical profile into the configured dictionary format."""
        output: Dict[str, Any] = {}
        missing_policy = self.config.on_missing
        field_meta = candidate.field_metadata or {}

        for field_conf in self.config.fields:
            query = field_conf.from_path or field_conf.path
            raw_val = self._extract_path(candidate, query)
            val = self._apply_normalization(raw_val, field_conf.normalize)

            def _is_val_missing(v: Any) -> bool:
                if v is None or v == "":
                    return True
                if isinstance(v, list):
                    return len(v) == 0 or all(_is_val_missing(item) for item in v)
                if isinstance(v, dict):
                    return len(v) == 0 or all(_is_val_missing(sub_v) for sub_v in v.values())
                return False

            is_missing = _is_val_missing(val)

            if is_missing:
                if field_conf.required or missing_policy == "error":
                    raise ValueError(f"Required field '{field_conf.path}' (from '{query}') is missing or empty.")
                elif missing_policy == "omit":
                    continue
                else:
                    output[field_conf.path] = None
            else:
                output[field_conf.path] = val

        # Handle skills object list stripping if confidence/provenance toggled off
        for key, val in output.items():
            if isinstance(val, list) and val and isinstance(val[0], dict):
                clean_list = []
                for item in val:
                    item_copy = dict(item)
                    if not self.config.include_confidence:
                        item_copy.pop("confidence", None)
                    if not self.config.include_provenance:
                        item_copy.pop("sources", None)
                        item_copy.pop("source", None)
                    clean_list.append(item_copy)
                output[key] = clean_list

        if not self.config.include_provenance:
            output.pop("provenance", None)

        # Attach top-level confidence & provenance metadata if requested
        if self.config.include_confidence:
            conf_map = {}
            for k, meta in field_meta.items():
                if isinstance(meta, dict) and "confidence" in meta:
                    conf_map[k] = meta["confidence"]
            output["_confidence"] = conf_map

        if self.config.include_provenance:
            prov_map = {}
            for k, meta in field_meta.items():
                if isinstance(meta, dict):
                    src = meta.get("source") or meta.get("sources") or "Merged"
                    method = meta.get("method", "deterministic_dedup")
                    prov_map[k] = {"source": src, "method": method}
            output["_provenance"] = prov_map

        def _post_clean(d: Any) -> Any:
            if isinstance(d, dict):
                cleaned = {}
                for k, v in d.items():
                    if k == "other" and v == []:
                        continue
                    cleaned[k] = _post_clean(v)
                return cleaned
            elif isinstance(d, list):
                return [_post_clean(x) for x in d]
            elif d == "":
                return None
            return d

        return _post_clean(output)
