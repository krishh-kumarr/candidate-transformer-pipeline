"""
Recruiter Notes Parser (.txt).
Extracts candidate information, skills, and observations from free-form recruiter notes.
"""
import re
from typing import List, Dict, Any
from .base import BaseParser


class NotesParser(BaseParser):
    def __init__(self):
        super().__init__(source_name="Recruiter Notes")

    def _parse_impl(self, file_path: str) -> List[Dict[str, Any]]:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()

        if not text.strip():
            return []

        # Extract Email
        email_match = re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", text)
        email = email_match.group(0).strip(".,") if email_match else None

        # Extract Phone
        phone_match = re.search(r"(\+?\d{1,3}[\s-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}", text)
        phone = phone_match.group(0).strip() if phone_match else None

        # Extract Name heuristic: "Candidate: Krish Kumar" or "Name: Krish Kumar"
        name_match = re.search(r"(?:Candidate|Name|Applicant):\s*([^\r\n]+)", text, re.IGNORECASE)
        name = name_match.group(1).strip() if name_match else None

        # Extract Skills based on keyword matching
        known_skills = [
            "C++", "JavaScript", "TypeScript", "Python", "Java", "Go", "C#",
            "Machine Learning", "Artificial Intelligence", "Kubernetes",
            "AWS", "GCP", "Docker", "React", "Node.js", "PostgreSQL"
        ]
        skills = []
        for kw in known_skills:
            if re.search(r"\b" + re.escape(kw) + r"\b", text, re.IGNORECASE):
                skills.append(kw)

        # Look for company mentions: e.g., "Worked at Google as Senior Engineer"
        experience = []
        comp_match = re.search(r"(?:worked at|previous company|ex-)\s*([A-Z][a-zA-Z0-9\s]+?)(?:\s+as\s+([A-Z][a-zA-Z0-9\s]+?))?(?:\.|\n|$)", text, re.IGNORECASE)
        if comp_match:
            comp = comp_match.group(1).strip()
            role = comp_match.group(2).strip() if comp_match.group(2) else "Software Engineer"
            experience.append({
                "company": comp,
                "title": role,
                "start": "",
                "end": "",
                "summary": "Inferred from Recruiter Notes"
            })

        return [{
            "name": name,
            "email": email,
            "phone": phone,
            "skills": skills,
            "experience": experience,
            "headline": text.strip()[:100] + "..." if len(text.strip()) > 100 else text.strip()
        }]
