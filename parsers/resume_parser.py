"""
Resume Parser for PDF, DOCX, and plain text files.
Extracts candidate contact details, skills, links, and experience using structured text analysis.
"""
import os
import re
from typing import List, Dict, Any
import pdfplumber
import docx
from .base import BaseParser


class ResumeParser(BaseParser):
    def __init__(self):
        super().__init__(source_name="Resume")

    def _extract_text(self, file_path: str) -> str:
        ext = os.path.splitext(file_path)[1].lower()
        text = ""
        if ext == ".pdf":
            text_chunks = []
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    chunk = page.extract_text(x_tolerance=1.2, y_tolerance=3)
                    if chunk:
                        text_chunks.append(chunk)
            text = "\n".join(text_chunks)
        elif ext in {".docx", ".doc"}:
            doc = docx.Document(file_path)
            text = "\n".join([para.text for para in doc.paragraphs if para.text])
        else:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()

        # Clean common PDF font extraction artifacts without breaking emails/URLs
        text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
        text = re.sub(r'([,;!?:])([A-Za-z])', r'\1 \2', text)
        text = re.sub(r'(\.)([A-Z])', r'\1 \2', text)
        return text

    def _parse_impl(self, file_path: str) -> List[Dict[str, Any]]:
        text = self._extract_text(file_path)
        if not text.strip():
            return []

        # Remove PDF artifacts like (cid:64), (cid:72), (cid:109) and fix OCR broken words
        text = re.sub(r'\(cid:\s*64\)', '@', text)
        text = re.sub(r'\(cid:\s*\d+\)', '', text)
        text = re.sub(r'\bi\s+OS\b', 'iOS', text)
        text = re.sub(r'\bSwift\s+UI\b', 'SwiftUI', text)
        text = re.sub(r'\bi\s+Pad\b', 'iPad', text)
        text = re.sub(r'\bi\s+Phone\b', 'iPhone', text)

        lines = [line.strip() for line in text.split("\n") if line.strip()]

        # 1. Extract Email
        email_match = re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", text)
        email = email_match.group(0).strip(".,") if email_match else None

        # 2. Extract Phone
        phone_match = re.search(r"(\+?\d{1,3}[\s-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}", text)
        phone = phone_match.group(0).strip() if phone_match else None

        # 3. Extract Candidate Name (Filter out known section headings)
        section_headings = {
            "PROFESSIONAL EXPERIENCE", "WORK EXPERIENCE", "EXPERIENCE", "TECHNICAL SKILLS",
            "SKILLS", "CORE COMPETENCIES", "EDUCATION", "PROJECTS", "SUMMARY", "PROFILE",
            "OBJECTIVE", "CONTACT DETAILS", "AWARDS & ACHIEVEMENTS", "SOFT SKILLS",
            "TOP PROJECTS", "ADDITIONAL PROJECTS", "CERTIFICATIONS", "CLUB MEMBERSHIPS",
            "TRAINING PROGRAMS", "ACTIVITIES"
        }
        name = None
        for line in lines[:10]:
            clean_l = line.strip().upper()
            if clean_l in section_headings or any(clean_l.startswith(h) for h in section_headings):
                continue
            if "@" in line or "http" in line or re.search(r"\d{4}", line):
                continue
            words = line.split()
            if 1 <= len(words) <= 4 and all(w[0].isupper() for w in words if w[0].isalpha()):
                name = line
                break
        if not name and lines:
            for line in lines[:5]:
                if line.strip().upper() not in section_headings:
                    name = line
                    break

        # 4. Extract Links
        links = {"linkedin": "", "github": "", "portfolio": "", "other": []}
        url_matches = re.findall(r"(https?://[^\s()]+|www\.[^\s()]+|[a-zA-Z0-9.-]+\.com/[^\s()]+)", text)
        for url in url_matches:
            url_lower = url.lower()
            if "linkedin.com" in url_lower:
                links["linkedin"] = url
            elif "github.com" in url_lower:
                links["github"] = url
            elif any(domain in url_lower for domain in ["portfolio", "github.io", "vercel.app", "netlify.app"]):
                links["portfolio"] = url
            else:
                if url not in links["other"]:
                    links["other"].append(url)

        # 5. Extract Skills
        skills = []
        known_tech_keywords = [
            "C++", "JavaScript", "TypeScript", "Python", "Java", "Go", "C#", "Machine Learning",
            "Artificial Intelligence", "Deep Learning", "Natural Language Processing", "Kubernetes",
            "AWS", "GCP", "Microsoft Azure", "Docker", "CI/CD", "React", "Node.js", "Vue.js",
            "Next.js", "Angular", "PostgreSQL", "MongoDB", "SQL", "MySQL", "Redis", "Pandas", "PyTorch", "TensorFlow",
            "Swift", "SwiftUI", "Xcode"
        ]
        for kw in known_tech_keywords:
            if re.search(r"\b" + re.escape(kw) + r"\b", text, re.IGNORECASE):
                if kw not in skills:
                    skills.append(kw)

        # Split resume into sections using headings
        current_section = "GENERAL"
        experience = []
        education = []

        non_exp_section_keywords = {
            "PROJECT", "PROJECTS", "TOP PROJECTS", "ADDITIONAL PROJECTS", "EDUCATION",
            "SKILLS", "TECHNICAL SKILLS", "AWARDS", "CERTIFICATIONS", "PUBLICATIONS",
            "SUMMARY", "LEADERSHIP", "ACHIEVEMENTS", "MEMBERSHIP", "MEMBERSHIPS",
            "CLUB", "CLUBS", "TRAINING", "VOLUNTEER", "REFERENCES", "LANGUAGES", "ACTIVITIES",
            "CONTACT DETAILS", "PROFILE", "OBJECTIVE", "ABOUT", "HONORS", "ORGANIZATIONS",
            "WORKSHOPS", "PROGRAMS", "EXTRACURRICULAR", "SOCIETY"
        }

        for i, line in enumerate(lines):
            clean_upper = line.strip().upper()
            words = clean_upper.split()

            # Check section heading switch
            if len(words) <= 8:
                if any(w in {"PROFESSIONAL", "WORK", "EMPLOYMENT", "EXPERIENCE", "HISTORY"} for w in words) and "EXPERIENCE" in clean_upper:
                    current_section = "EXPERIENCE"
                    continue
                elif len(words) <= 6 and "EDUCATION" in clean_upper:
                    current_section = "EDUCATION"
                    continue
                elif any(h in clean_upper for h in non_exp_section_keywords):
                    current_section = "OTHER"
                    continue
                # If short title/uppercase line not matching job dates or bullet point, check if it's a non-job heading switch
                elif len(words) <= 5 and not re.search(r'\d{4}', line) and not re.match(r'^[⋄•*·o\-]', line.strip()):
                    if any(kw in clean_upper for kw in ["STUDENT PROGRAM", "CLUB", "IEEE", "WORKSHOP", "PROFILE"]):
                        current_section = "OTHER"
                        continue

            # Parse Experience ONLY inside EXPERIENCE section
            if current_section == "EXPERIENCE":
                # Check for stray heading keywords that might have slipped past
                if any(kw in clean_upper for kw in ["PROFILE", "STUDENT PROGRAM", "IEEE CLUB", "TOP PROJECTS", "CLUB MEMBERSHIP"]):
                    current_section = "OTHER"
                    continue

                date_match = re.search(r'([A-Za-z]{3}\s*\d{4}|\d{4})\s*[-–]\s*([A-Za-z]{3}\s*\d{4}|\d{4}|Present)', line, re.IGNORECASE)
                if date_match:
                    title_company_part = line[:date_match.start()].strip().strip(",-–| ")
                    if len(title_company_part) < 3 and i > 0:
                        for j in range(i - 1, -1, -1):
                            prev = lines[j].strip()
                            if prev and not re.search(r'^[⋄•*·o\-]', prev):
                                title_company_part = prev
                                break
                    company = ""
                    title = title_company_part
                    sep_match = re.search(r'\s+(?:at|@|–|-|\|)\s+', title_company_part, re.IGNORECASE)
                    if sep_match:
                        title = title_company_part[:sep_match.start()].strip()
                        company = title_company_part[sep_match.end():].strip()
                    elif "," in title_company_part:
                        parts = title_company_part.split(",", 1)
                        title = parts[0].strip()
                        company = parts[1].strip()
                    elif i >= 2 and not company:
                        prev1 = lines[i-1].strip()
                        prev2 = lines[i-2].strip()
                        if prev1 and prev2 and len(prev1.split()) <= 6 and len(prev2.split()) <= 6:
                            title = prev2
                            company = prev1

                    # Ignore malformed or extracurricular/club/training objects
                    if not company or company.lower() in {"unknown company", "company", "unknown", ""} or not title or title.lower() in {"role", "unknown", ""}:
                        continue
                    comb_lower = (company + " " + title).lower()
                    if any(x in comb_lower for x in ["student developer", "club", "society", "training", "parent bud", "hackathon"]):
                        continue

                    experience.append({
                        "company": company,
                        "title": title,
                        "start": date_match.group(1).strip(),
                        "end": date_match.group(2).strip(),
                        "summary": ""
                    })
                else:
                    if experience and line.strip():
                        # Don't append lines that look like leaked profile or club descriptions
                        clean_line = re.sub(r'^[⋄•*·o\-]\s*', '', line.strip())
                        if any(x in clean_line.lower() for x in ["profile", "selected among top students", "led workshops", "ieee club"]):
                            continue
                        curr_sum = experience[-1].get("summary", "")
                        experience[-1]["summary"] = (curr_sum + " " + clean_line).strip()

            # Parse Education ONLY from Education section
            elif current_section == "EDUCATION":
                if re.match(r'^[⋄•*·o\-]', line.strip()):
                    continue
                if any(kw in line.lower() for kw in ["university", "college", "institute", "school"]):
                    year_match = re.search(r"\b(20\d{2})\b", line)
                    inst_name = re.split(r'[-–\d]', line)[0].strip()
                    clean_inst = re.sub(r'^[⋄•*·o\-]\s*', '', inst_name).strip()
                    if clean_inst and clean_inst.lower() not in {"unknown institution", "institution", "university", "college", "school"}:
                        education.append({
                            "institution": clean_inst,
                            "degree": "Degree/Diploma",
                            "field": "General",
                            "end_year": year_match.group(1) if year_match else ""
                        })

        return [{
            "name": name,
            "email": email,
            "phone": phone,
            "links": links,
            "skills": skills,
            "experience": experience,
            "education": education
        }]
