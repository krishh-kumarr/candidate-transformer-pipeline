"""
Recruiter CSV Parser.
Maps fields like name, email, phone, current_company, title into standardized dictionaries.
"""
from typing import List, Dict, Any
import pandas as pd
from .base import BaseParser


class CSVParser(BaseParser):
    def __init__(self):
        super().__init__(source_name="Recruiter CSV")

    def _parse_impl(self, file_path: str) -> List[Dict[str, Any]]:
        df = pd.read_csv(file_path, keep_default_na=False)
        records = []

        # Normalize column headers to lower case and strip whitespace
        df.columns = [str(col).strip().lower() for col in df.columns]

        for _, row in df.iterrows():
            name = row.get("name") or row.get("full_name") or row.get("candidate_name") or None
            email = row.get("email") or row.get("mail") or row.get("email_address") or None
            phone = str(row.get("phone") or row.get("mobile") or row.get("contact") or "").strip()
            if not phone or phone == "nan":
                phone = None

            company = row.get("current_company") or row.get("company") or row.get("organization") or ""
            title = row.get("title") or row.get("designation") or row.get("role") or ""

            experience = []
            if company or title:
                experience.append({
                    "company": str(company).strip(),
                    "title": str(title).strip(),
                    "start": "Present",
                    "end": "Present",
                    "summary": "Current role from Recruiter CSV"
                })

            records.append({
                "name": str(name).strip() if name else None,
                "email": str(email).strip() if email else None,
                "phone": phone,
                "experience": experience,
                "skills": []
            })

        return records
