"""
ATS JSON Parser.
Maps ATS-specific JSON fields (candidateName, mail, mobile, designation, organization) into standard records.
"""
import json
from typing import List, Dict, Any
from .base import BaseParser


class ATSParser(BaseParser):
    def __init__(self):
        super().__init__(source_name="ATS JSON")

    def _parse_impl(self, file_path: str) -> List[Dict[str, Any]]:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if isinstance(data, dict):
            items = [data]
        elif isinstance(data, list):
            items = data
        else:
            return []

        records = []
        for item in items:
            if not isinstance(item, dict):
                continue

            p = item.get("profile") if isinstance(item.get("profile"), dict) else item

            cand_id = item.get("candidateId") or item.get("candidate_id") or p.get("candidateId") or p.get("candidate_id") or item.get("id") or p.get("id")
            name = p.get("fullName") or p.get("candidateName") or p.get("name") or item.get("candidateName") or item.get("name")
            email = p.get("primaryEmail") or p.get("email") or p.get("mail") or item.get("mail") or item.get("email")
            phone = p.get("phoneNumber") or p.get("phone") or p.get("mobile") or item.get("mobile") or item.get("phone")
            headline = p.get("headline") or item.get("headline")
            location = p.get("location") or item.get("location")
            links = p.get("links") or item.get("links")

            # Parse experience
            experience = []
            raw_exps = p.get("experience") or item.get("experience")
            if isinstance(raw_exps, list):
                for e in raw_exps:
                    if isinstance(e, dict):
                        experience.append({
                            "company": str(e.get("company") or e.get("organization") or "").strip(),
                            "title": str(e.get("title") or e.get("designation") or "").strip(),
                            "start": str(e.get("startDate") or e.get("start") or "").strip(),
                            "end": str(e.get("endDate") or e.get("end") or "").strip(),
                            "summary": str(e.get("summary") or e.get("description") or "").strip(),
                        })
            if not experience:
                designation = p.get("currentTitle") or p.get("designation") or item.get("designation") or item.get("title") or ""
                organization = p.get("currentCompany") or p.get("organization") or item.get("organization") or item.get("company") or ""
                if designation or organization:
                    experience.append({
                        "company": str(organization).strip(),
                        "title": str(designation).strip(),
                        "start": "",
                        "end": "",
                        "summary": "Role from ATS export"
                    })

            # Parse education
            education = []
            raw_edus = p.get("education") or item.get("education")
            if isinstance(raw_edus, list):
                for edu in raw_edus:
                    if isinstance(edu, dict):
                        education.append({
                            "institution": str(edu.get("institution") or edu.get("school") or "").strip(),
                            "degree": str(edu.get("degree") or "").strip(),
                            "field": str(edu.get("field") or edu.get("major") or "").strip(),
                            "end_year": str(edu.get("graduationYear") or edu.get("end_year") or "").strip(),
                        })

            skills = p.get("skills") or item.get("skills") or []
            if isinstance(skills, str):
                skills = [s.strip() for s in skills.split(",") if s.strip()]

            record = {
                "name": str(name).strip() if name else None,
                "email": str(email).strip() if email else None,
                "phone": str(phone).strip() if phone else None,
                "headline": str(headline).strip() if headline else None,
                "location": location,
                "links": links,
                "experience": experience,
                "education": education,
                "skills": skills
            }
            if cand_id:
                record["candidate_id"] = str(cand_id).strip()
            records.append(record)

        return records
