"""
Merge Engine for combining candidate records from multiple heterogeneous sources.
Applies deterministic conflict resolution, deduplication, and confidence/provenance tracking.
"""
import os
import re
import uuid
from typing import List, Dict, Any, Tuple
from models.schema import CanonicalCandidate, SkillItem, ExperienceItem, EducationItem, Location, Links
from normalizers.phone import normalize_phone
from normalizers.date import normalize_date
from normalizers.skills import normalize_skill
from normalizers.email import normalize_email
from normalizers.location import normalize_location
from .confidence import get_source_confidence


def clean_src(rec: Dict[str, Any]) -> str:
    s = rec.get("source_file") or rec.get("source_type", "Unknown")
    return os.path.basename(str(s)) if isinstance(s, str) else str(s)


class MergeEngine:
    def __init__(self):
        pass

    def merge_records(self, records: List[Dict[str, Any]]) -> CanonicalCandidate:
        """
        Merges a list of candidate records into one canonical candidate profile.
        Deterministic strategy: Highest confidence source wins for single values.
        Union with deduplication for multi-value arrays.
        """
        if not records:
            return CanonicalCandidate(candidate_id=str(uuid.uuid4())[:8])

        # Sort records descending by source confidence so highest confidence comes first
        sorted_records = sorted(
            records,
            key=lambda r: get_source_confidence(r.get("source_type", "")),
            reverse=True
        )

        field_metadata: Dict[str, Any] = {}

        candidate_id: str | None = None
        for rec in sorted_records:
            cid = rec.get("candidate_id") or rec.get("id")
            if cid:
                candidate_id = str(cid).strip()
                source_name = clean_src(rec)
                conf = get_source_confidence(rec.get("source_type", ""))
                field_metadata["candidate_id"] = {"source": source_name, "confidence": conf, "method": "exact_match"}
                break
        if not candidate_id:
            candidate_id = str(uuid.uuid4())[:8]
            field_metadata["candidate_id"] = {"source": "Generated", "confidence": 1.0, "method": "uuid_fallback"}

        full_name: str | None = None
        headline: str | None = None
        years_exp: float | None = None

        # 1. Single value resolution (highest confidence wins)
        for rec in sorted_records:
            source_name = clean_src(rec)
            conf = get_source_confidence(rec.get("source_type", ""))

            if not full_name and rec.get("name"):
                full_name = str(rec["name"]).strip()
                field_metadata["full_name"] = {"source": source_name, "confidence": conf, "method": "exact_match"}

            if not headline and rec.get("headline"):
                headline = str(rec["headline"]).strip()
                field_metadata["headline"] = {"source": source_name, "confidence": conf, "method": "extracted"}

            if years_exp is None and rec.get("years_experience") is not None:
                try:
                    years_exp = float(rec["years_experience"])
                    field_metadata["years_experience"] = {"source": source_name, "confidence": conf, "method": "numeric"}
                except (ValueError, TypeError):
                    pass

        # 2. Multi-value deduplication: Emails
        seen_emails = set()
        emails = []
        email_sources = []
        max_email_conf = 0.0
        for rec in sorted_records:
            source_name = clean_src(rec)
            conf = get_source_confidence(rec.get("source_type", ""))
            raw_email = rec.get("email")
            if raw_email:
                norm = normalize_email(str(raw_email))
                if norm and norm not in seen_emails:
                    seen_emails.add(norm)
                    emails.append(norm)
                    email_sources.append(source_name)
                    if conf > max_email_conf:
                        max_email_conf = conf

        field_metadata["emails"] = {
            "sources": list(set(email_sources)),
            "confidence": max_email_conf if emails else 0.0,
            "method": "normalized_union"
        }

        # 3. Multi-value deduplication: Phones
        seen_phones = set()
        phones = []
        phone_sources = []
        max_phone_conf = 0.0
        for rec in sorted_records:
            source_name = clean_src(rec)
            conf = get_source_confidence(rec.get("source_type", ""))
            raw_phone = rec.get("phone")
            if raw_phone:
                norm = normalize_phone(str(raw_phone))
                if norm and norm not in seen_phones:
                    seen_phones.add(norm)
                    phones.append(norm)
                    phone_sources.append(source_name)
                    if conf > max_phone_conf:
                        max_phone_conf = conf

        field_metadata["phones"] = {
            "sources": list(set(phone_sources)),
            "confidence": max_phone_conf if phones else 0.0,
            "method": "e164_normalization"
        }

        # 4. Multi-value deduplication: Skills
        skill_map: Dict[str, Tuple[float, List[str]]] = {}  # norm_skill -> (max_conf, sources)
        for rec in sorted_records:
            source_name = clean_src(rec)
            conf = get_source_confidence(rec.get("source_type", ""))
            raw_skills = rec.get("skills") or []
            for sk in raw_skills:
                norm_sk = normalize_skill(str(sk))
                if norm_sk:
                    lower_k = norm_sk.lower()
                    if lower_k in skill_map:
                        curr_conf, curr_srcs = skill_map[lower_k]
                        if source_name not in curr_srcs:
                            curr_srcs.append(source_name)
                        skill_map[lower_k] = (max(curr_conf, conf), curr_srcs)
                    else:
                        skill_map[lower_k] = (conf, [source_name])

        skills = []
        for norm_sk_lower, (conf, srcs) in skill_map.items():
            # Find title/canonical formatting
            sk_name = norm_sk_lower.title()
            for rec in sorted_records:
                for raw_sk in (rec.get("skills") or []):
                    if normalize_skill(str(raw_sk)).lower() == norm_sk_lower:
                        sk_name = normalize_skill(str(raw_sk))
                        break
            skills.append(SkillItem(name=sk_name, confidence=conf, sources=srcs))

        skills.sort(key=lambda s: s.name.lower())

        field_metadata["skills"] = {
            "source": "Merged" if len(skills) > 1 else (skills[0].sources[0] if skills and skills[0].sources else "Unknown"),
            "count": len(skills),
            "confidence": max([s.confidence for s in skills], default=0.0),
            "method": "canonical_taxonomy"
        }

        # 5. Experience deduplication (Smart role & company merging)
        exp_list: List[ExperienceItem] = []
        for rec in sorted_records:
            source_name = clean_src(rec)
            conf = get_source_confidence(rec.get("source_type", ""))
            raw_exps = rec.get("experience") or []
            for exp in raw_exps:
                if not isinstance(exp, dict):
                    continue
                comp = str(exp.get("company", "")).strip()
                title = str(exp.get("title", "")).strip()
                if not comp and not title:
                    continue
                start = normalize_date(exp.get("start")) or ""
                end = normalize_date(exp.get("end")) or ""
                summary = str(exp.get("summary", "")).strip()

                # Check for existing redundant entry
                merged = False
                for existing in exp_list:
                    c1, c2 = existing.company.lower(), comp.lower()
                    t1, t2 = existing.title.lower(), title.lower()
                    comp_match = (c1 == c2) or (len(c1) > 2 and len(c2) > 2 and (c1 in c2 or c2 in c1))
                    title_match = (t1 == t2) or (len(t1) > 3 and len(t2) > 3 and (t1 in t2 or t2 in t1))
                    swapped_match = (c1 == t2 and t1 == c2) or (len(c1) > 2 and len(c2) > 2 and ((c1 in t2 or t2 in c1) and (t1 in c2 or c2 in t1)))

                    if (comp_match and (title_match or "intern" in t1 and "intern" in t2 or "engineer" in t1 and "engineer" in t2)) or swapped_match:
                        if swapped_match:
                            # Prefer the version where title contains role keywords or start date is present
                            role_kw = {"engineer", "developer", "intern", "manager", "director", "consultant", "staff"}
                            if any(w in c1 for w in role_kw) and not any(w in t1 for w in role_kw):
                                existing.company, existing.title = existing.title, existing.company
                        else:
                            if len(comp) > len(existing.company) and "engineer" not in comp.lower():
                                existing.company = comp
                            if len(title) > len(existing.title) and "role from ats" not in title.lower():
                                existing.title = title
                        if not existing.start and start:
                            existing.start = start
                        if not existing.end and end:
                            existing.end = end
                        if summary and ("role from ats" in existing.summary.lower() or len(summary) > len(existing.summary)):
                            existing.summary = summary
                        merged = True
                        break
                if not merged:
                    exp_list.append(ExperienceItem(
                        company=comp,
                        title=title,
                        start=start,
                        end=end,
                        summary=summary,
                        confidence=conf,
                        source=source_name
                    ))

        exp_list.sort(key=lambda e: (e.start or ""), reverse=True)

        field_metadata["experience"] = {
            "source": "Merged" if len(exp_list) > 1 else (exp_list[0].source if exp_list else "Unknown"),
            "count": len(exp_list),
            "confidence": max([e.confidence for e in exp_list], default=0.0),
            "method": "deterministic_dedup"
        }

        # 6. Education deduplication (Smart institution semantic merging)
        edu_list: List[EducationItem] = []
        edu_srcs = set()
        for rec in sorted_records:
            source_name = clean_src(rec)
            conf = get_source_confidence(rec.get("source_type", ""))
            raw_edus = rec.get("education") or []
            for edu in raw_edus:
                if not isinstance(edu, dict):
                    continue
                inst = str(edu.get("institution", "")).strip()
                if not inst or inst.startswith("•") or inst.startswith("*") or inst.startswith("-"):
                    continue
                degree = str(edu.get("degree", "")).strip()
                field = str(edu.get("field", "")).strip()
                end_year = str(edu.get("end_year", "")).strip()

                generic_words = {"university", "college", "institute", "school", "of", "science", "and", "technology", "&", "the", "in", "for"}
                tokens = {w for w in re.findall(r'[a-z]+', inst.lower()) if w not in generic_words and len(w) > 1}

                merged = False
                for existing in edu_list:
                    ex_tokens = {w for w in re.findall(r'[a-z]+', existing.institution.lower()) if w not in generic_words and len(w) > 1}
                    if (tokens and ex_tokens and tokens.intersection(ex_tokens)) or (inst.lower() in existing.institution.lower()) or (existing.institution.lower() in inst.lower()):
                        if len(inst) > len(existing.institution):
                            existing.institution = inst
                        if degree and degree.lower() not in {"degree/diploma", "general", ""}:
                            existing.degree = degree
                        if field and field.lower() not in {"general", ""}:
                            existing.field = field
                        if not existing.end_year and end_year:
                            existing.end_year = end_year
                        if source_name not in existing.source:
                            existing.source = f"{existing.source}, {source_name}"
                        edu_srcs.add(source_name)
                        merged = True
                        break
                if not merged:
                    edu_list.append(EducationItem(
                        institution=inst,
                        degree=degree or "Degree/Diploma",
                        field=field or "General",
                        end_year=end_year,
                        confidence=conf,
                        source=source_name
                    ))
                    edu_srcs.add(source_name)

        field_metadata["education"] = {
            "source": ", ".join(sorted(edu_srcs)) if edu_srcs else "Unknown",
            "count": len(edu_list),
            "confidence": max([e.confidence for e in edu_list], default=0.0),
            "method": "deterministic_dedup"
        }

        # 7. Location merging
        loc = Location()
        loc_srcs = set()
        loc_conf = 0.0
        for rec in sorted_records:
            raw_loc = rec.get("location") or {}
            if isinstance(raw_loc, dict) and any(raw_loc.values()):
                src = clean_src(rec)
                cnf = get_source_confidence(rec.get("source_type", ""))
                if not loc.city and raw_loc.get("city"):
                    loc.city = str(raw_loc["city"]).strip()
                    loc_srcs.add(src)
                    loc_conf = max(loc_conf, cnf)
                if not loc.region and raw_loc.get("region"):
                    loc.region = str(raw_loc["region"]).strip()
                    loc_srcs.add(src)
                if not loc.country and raw_loc.get("country"):
                    loc.country = str(raw_loc["country"]).strip()
                    loc_srcs.add(src)
        c, r, co = normalize_location(loc.city or "", loc.region or "", loc.country or "")
        loc.city = c
        loc.region = r
        loc.country = co
        field_metadata["location"] = {"source": ", ".join(sorted(loc_srcs)) if loc_srcs else "Unknown", "confidence": loc_conf or 0.8, "method": "iso3166_normalization"}

        # 8. Links merging
        links = Links()
        link_srcs = set()
        links_conf = 0.0
        for rec in sorted_records:
            raw_links = rec.get("links") or {}
            if isinstance(raw_links, dict) and any(raw_links.values()):
                src = clean_src(rec)
                cnf = get_source_confidence(rec.get("source_type", ""))
                if not links.linkedin and raw_links.get("linkedin"):
                    links.linkedin = str(raw_links["linkedin"]).strip()
                    link_srcs.add(src)
                    links_conf = max(links_conf, cnf)
                if not links.github and raw_links.get("github"):
                    links.github = str(raw_links["github"]).strip()
                    link_srcs.add(src)
                    links_conf = max(links_conf, cnf)
                if not links.portfolio and raw_links.get("portfolio"):
                    links.portfolio = str(raw_links["portfolio"]).strip()
                    link_srcs.add(src)
                    links_conf = max(links_conf, cnf)
                for oth in (raw_links.get("other") or []):
                    if oth not in links.other:
                        links.other.append(str(oth).strip())
                        link_srcs.add(src)
        field_metadata["links"] = {"source": ", ".join(sorted(link_srcs)) if link_srcs else "Unknown", "confidence": links_conf or 0.8, "method": "url_dedup"}

        # Calculate years_experience strictly from valid experience entries
        import datetime
        now_year = datetime.datetime.now().year
        now_month = datetime.datetime.now().month
        total_months = 0
        for exp in exp_list:
            s_year, s_month = None, None
            e_year, e_month = None, None
            if exp.start:
                m = re.search(r'(\d{4})(?:-(\d{2}))?', exp.start)
                if m:
                    s_year = int(m.group(1))
                    s_month = int(m.group(2)) if m.group(2) else 1
            if exp.end and exp.end.lower() not in {"present", "current", "now"}:
                m = re.search(r'(\d{4})(?:-(\d{2}))?', exp.end)
                if m:
                    e_year = int(m.group(1))
                    e_month = int(m.group(2)) if m.group(2) else 12
            elif exp.end and exp.end.lower() in {"present", "current", "now"}:
                e_year, e_month = now_year, now_month
            elif not exp.end and s_year:
                e_year, e_month = now_year, now_month

            if s_year and e_year and (e_year > s_year or (e_year == s_year and e_month >= s_month)):
                months = (e_year - s_year) * 12 + (e_month - s_month)
                if months > 0:
                    total_months += months
        calc_years = round(total_months / 12.0, 1)
        years_exp = calc_years

        field_metadata["years_experience"] = {"source": exp_list[0].source if exp_list else "Calculated", "confidence": 0.95 if exp_list else 0.5, "method": "calculated_from_experience"}
        
        final_headline = headline or (f"{exp_list[0].title} at {exp_list[0].company}" if exp_list else "")
        if "headline" not in field_metadata:
            field_metadata["headline"] = {"source": exp_list[0].source if exp_list else "Derived", "confidence": 0.9 if exp_list else 0.5, "method": "derived_from_experience" if exp_list else "default"}

        # Calculate overall confidence & provenance list
        conf_scores = [v.get("confidence", 0.8) for v in field_metadata.values() if isinstance(v, dict) and "confidence" in v]
        base_conf = sum(conf_scores) / len(conf_scores) if conf_scores else 0.85
        missing_count = sum(1 for v in [full_name, emails, phones, loc.city, skills, exp_list] if not v)
        penalty = missing_count * 0.08
        avg_conf = round(min(0.97, max(0.55, base_conf - penalty)), 2)

        prov_list = []
        for f_name, meta in field_metadata.items():
            if isinstance(meta, dict):
                src = meta.get("source") or meta.get("sources") or "Merged"
                prov_list.append({
                    "field": f_name,
                    "source": src,
                    "method": meta.get("method", "deterministic_dedup")
                })

        return CanonicalCandidate(
            candidate_id=candidate_id,
            full_name=full_name,
            emails=emails,
            phones=phones,
            location=loc,
            links=links,
            headline=final_headline,
            years_experience=years_exp,
            skills=skills,
            experience=exp_list,
            education=edu_list,
            provenance=prov_list,
            overall_confidence=avg_conf,
            field_metadata=field_metadata
        )
